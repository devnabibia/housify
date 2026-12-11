from datetime import date, datetime

from flask import abort, current_app, flash, jsonify, redirect, render_template, request, send_from_directory, url_for
from sqlalchemy import text
from flask_login import current_user, login_required

from . import main
from .. import db, photos
from ..models import Booking, Listing, Timeslot, User
from .forms import BookingForm, ListingForm, TestForm, UpdateProfile


@main.route("/healthz")
def healthz():
    """Readiness endpoint: return healthy only when the database is reachable."""
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db.session.rollback()
        current_app.logger.exception("Housify health check could not reach the database")
        return jsonify(status="unhealthy", database="unavailable"), 503
    return jsonify(status="ok", database="ok"), 200


@main.route("/uploads/<path:filename>")
def uploaded_file(filename):
    # send_from_directory prevents path traversal and serves files from the
    # configured persistent upload directory (e.g. Railway's mounted volume).
    return send_from_directory(current_app.config["UPLOADED_PHOTOS_DEST"], filename)


@main.route("/", methods=["GET"])
def index():
    query = Listing.query
    search = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    category = request.args.get("category", "").strip().lower()
    bedrooms = request.args.get("bedrooms", "").strip()
    min_price = request.args.get("min_price", "").strip()
    max_price = request.args.get("max_price", "").strip()

    if search:
        pattern = f"%{search}%"
        query = query.filter(db.or_(
            Listing.title.ilike(pattern),
            Listing.location.ilike(pattern),
            Listing.description.ilike(pattern),
        ))
    if location:
        query = query.filter(Listing.location == location)
    if category in {"apartment", "bungalow", "maisonette"}:
        query = query.filter(Listing.category == category)
    if bedrooms:
        query = query.filter(Listing.bedrooms == bedrooms)
    try:
        if min_price:
            query = query.filter(Listing.pricing >= int(min_price))
        if max_price:
            query = query.filter(Listing.pricing <= int(max_price))
    except ValueError:
        flash("Enter valid numbers for the price range.", "warning")
        return redirect(url_for("main.index"))

    listings = query.order_by(Listing.id.desc()).all()
    return render_template(
        "index.html", title="Housify | Find your next home",
        listing=listings, search=search, selected_location=location,
        selected_category=category, selected_bedrooms=bedrooms,
        min_price=min_price, max_price=max_price, result_count=len(listings),
    )


@main.route("/agent/dashboard")
@login_required
def agent_dashboard():
    listings = Listing.query.filter_by(lister_id=current_user.id).order_by(Listing.id.desc()).all()
    bookings = Booking.query.filter_by(lister_id=current_user.id).order_by(Booking.id.desc()).all()
    return render_template(
        "agent/dashboard.html", title="Agent dashboard | Housify",
        listings=listings, bookings=bookings,
        listing_count=len(listings), booking_count=len(bookings),
    )


@main.route("/user/<uname>")
@login_required
def profile(uname):
    user = User.query.filter_by(username=uname).first_or_404()
    listings = Listing.query.filter_by(lister_id=user.id).order_by(Listing.id.desc()).all()
    bookings = Booking.query.filter_by(lister_id=user.id).order_by(Booking.id.desc()).all() if user.id == current_user.id else []
    return render_template("profile/profile.html", user=user, title=f"{uname.capitalize()}'s Profile", listings=listings, bookings=bookings)


@main.route("/listing/new", methods=["GET", "POST"])
@login_required
def listing():
    form = ListingForm()
    if form.validate_on_submit():
        new_listing = Listing(title=form.title.data.strip(), location=form.location.data,
            category=form.category.data, pricing=form.pricing.data, bedrooms=form.bedrooms.data,
            description=form.description.data.strip(), user=current_user)
        new_listing.save_listing()
        flash("Property created. Add a cover photo and viewing times.", "success")
        return redirect(url_for("main.listing_times", listing_id=new_listing.id))
    return render_template("listing.html", list_form=form, title="Add a property")


@main.route("/listing/<int:listing_id>/times", methods=["GET", "POST"])
@login_required
def listing_times(listing_id):
    listing = Listing.query.get_or_404(listing_id)
    if listing.user != current_user:
        abort(403)
    form = TestForm()
    if request.method == "POST" and "photo" in request.files:
        photo = request.files["photo"]
        if not photo or not photo.filename:
            flash("Choose an image before uploading.", "warning")
        else:
            filename = photos.save(photo)
            listing.featured_pic_path = f"photos/{filename}"
            db.session.commit()
            flash("Property photo uploaded.", "success")
        return redirect(url_for("main.listing_times", listing_id=listing.id))
    if form.validate_on_submit():
        try:
            slot_date = datetime.strptime(request.form.get("party-date", ""), "%Y-%m-%d").date()
            start_time = datetime.strptime(request.form.get("party-time", ""), "%H:%M").time()
            end_time = datetime.strptime(request.form.get("party-time2", ""), "%H:%M").time()
        except ValueError:
            flash("Enter a valid date, start time and end time.", "danger")
        else:
            if slot_date < date.today():
                flash("A viewing date cannot be in the past.", "danger")
            elif start_time >= end_time:
                flash("The end time must be later than the start time.", "danger")
            else:
                Timeslot(date=slot_date, start_time=start_time, end_time=end_time, listing_id=listing.id).save_timeslot()
                flash("Viewing time published.", "success")
                return redirect(url_for("main.single_listing", listing_id=listing.id))
    return render_template("listing_times.html", list_form=form, listing=listing, today=date.today().isoformat())


@main.route("/listing/<int:listing_id>")
def single_listing(listing_id):
    listing = Listing.query.get_or_404(listing_id)
    timeslots = Timeslot.query.filter_by(listing_id=listing.id).order_by(Timeslot.date, Timeslot.start_time).all()
    user = User.query.get_or_404(listing.lister_id)
    return render_template("single-listing.html", title=listing.title, listing=listing, timeslots=timeslots, user=user)


@main.route("/listing/<int:listing_id>/book/<int:timeslot_id>", methods=["GET", "POST"])
def booktime(listing_id, timeslot_id):
    listing = Listing.query.get_or_404(listing_id)
    timeslot = Timeslot.query.filter_by(id=timeslot_id, listing_id=listing.id).first_or_404()
    if Booking.query.filter_by(timeslot_id=timeslot.id).first():
        flash("This viewing time has already been booked.", "warning")
        return redirect(url_for("main.single_listing", listing_id=listing.id))
    form = BookingForm()
    if form.validate_on_submit():
        booking = Booking(name=form.name.data.strip(), email=form.email.data.strip().lower(),
            contact=form.contact.data.strip(), listing_id=listing.id,
            timeslot_id=timeslot.id, lister_id=listing.lister_id)
        db.session.add(booking)
        db.session.commit()
        flash("Your viewing appointment has been booked.", "success")
        return redirect(url_for("main.single_listing", listing_id=listing.id))
    return render_template("booking.html", title="Book a viewing", booking_form=form, listing=listing, timeslots=[timeslot])


@main.route("/user/<uname>/update", methods=["GET", "POST"])
@login_required
def update_profile(uname):
    user = User.query.filter_by(username=uname).first_or_404()
    if user.id != current_user.id:
        abort(403)
    form = UpdateProfile()
    if form.validate_on_submit():
        user.bio = form.bio.data.strip()
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("main.profile", uname=user.username))
    return render_template("profile/update.html", form=form)


@main.route("/user/<uname>/update/pic", methods=["POST"])
@login_required
def update_pic(uname):
    user = User.query.filter_by(username=uname).first_or_404()
    if user.id != current_user.id:
        abort(403)
    photo = request.files.get("photo")
    if photo and photo.filename:
        filename = photos.save(photo)
        user.profile_pic_path = f"photos/{filename}"
        db.session.commit()
        flash("Profile photo updated.", "success")
    else:
        flash("Choose an image to upload.", "warning")
    return redirect(url_for("main.profile", uname=uname))


@main.route("/user/profile/booking/")
@login_required
def booking():
    return redirect(url_for("main.profile", uname=current_user.username))
