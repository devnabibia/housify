import pytest

from app import create_app, db
from app.models import Booking, Listing, Timeslot, User


@pytest.fixture()
def app():
    app = create_app("test")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Housify" in response.data or b"PROPERTIES FOR RENT" in response.data


def test_booking_rejects_timeslot_from_another_listing(app, client):
    with app.app_context():
        owner = User(username="agent", email="agent@example.com", password="test-password")
        db.session.add(owner)
        db.session.flush()

        first_listing = Listing(
            title="First home", location="karen", description="A home",
            category="apartment", bedrooms="2 Bedroom", pricing=50000,
            user=owner,
        )
        second_listing = Listing(
            title="Second home", location="runda", description="Another home",
            category="bungalow", bedrooms="3 Bedroom", pricing=80000,
            user=owner,
        )
        db.session.add_all([first_listing, second_listing])
        db.session.flush()

        slot = Timeslot(
            date=__import__("datetime").date.today(),
            start_time=__import__("datetime").time(10, 0),
            end_time=__import__("datetime").time(11, 0),
            listing_id=first_listing.id,
        )
        db.session.add(slot)
        db.session.commit()
        listing_id = second_listing.id
        slot_id = slot.id

    response = client.get(f"/listing/{listing_id}/book/{slot_id}")
    assert response.status_code == 404


def test_already_booked_slot_cannot_be_booked_again(app, client):
    with app.app_context():
        owner = User(username="owner", email="owner@example.com", password="test-password")
        db.session.add(owner)
        db.session.flush()
        listing = Listing(
            title="Available home", location="westlands", description="Nice home",
            category="apartment", bedrooms="1 Bedroom", pricing=40000,
            user=owner,
        )
        db.session.add(listing)
        db.session.flush()
        slot = Timeslot(
            date=__import__("datetime").date.today(),
            start_time=__import__("datetime").time(9, 0),
            end_time=__import__("datetime").time(10, 0),
            listing_id=listing.id,
        )
        db.session.add(slot)
        db.session.flush()
        db.session.add(Booking(
            name="Customer", email="customer@example.com", contact="+254700000000",
            listing_id=listing.id, lister_id=owner.id, timeslot_id=slot.id,
        ))
        db.session.commit()
        listing_id = listing.id
        slot_id = slot.id

    response = client.get(f"/listing/{listing_id}/book/{slot_id}")
    assert response.status_code == 302


def test_property_search_filters_by_category_and_price(app, client):
    with app.app_context():
        owner = User(username="search-agent", email="search-agent@example.com", password="test-password")
        db.session.add(owner)
        db.session.flush()
        db.session.add_all([
            Listing(title="Affordable apartment", location="karen", description="Quiet home",
                    category="apartment", bedrooms="2 Bedroom", pricing=45000, user=owner),
            Listing(title="Luxury bungalow", location="runda", description="Large garden",
                    category="bungalow", bedrooms="3 Bedroom", pricing=150000, user=owner),
        ])
        db.session.commit()

    response = client.get("/?category=apartment&min_price=30000&max_price=60000")
    assert response.status_code == 200
    assert b"Affordable apartment" in response.data
    assert b"Luxury bungalow" not in response.data
    assert b"1 found" in response.data


def test_invalid_price_filter_redirects_safely(client):
    response = client.get("/?min_price=not-a-number")
    assert response.status_code == 302


def test_uploaded_files_are_served_from_configured_directory(app, client, tmp_path):
    image = tmp_path / "property-photo.txt"
    image.write_text("test photo content", encoding="utf-8")
    app.config["UPLOADED_PHOTOS_DEST"] = str(tmp_path)

    response = client.get("/uploads/property-photo.txt")
    assert response.status_code == 200
    assert response.data == b"test photo content"


def test_upload_directory_is_created_when_app_starts(tmp_path, monkeypatch):
    from config import TestConfig

    monkeypatch.setattr(TestConfig, "UPLOADED_PHOTOS_DEST", str(tmp_path / "uploads"))
    create_app("test")
    assert (tmp_path / "uploads").is_dir()


def test_health_endpoint_checks_database_and_returns_security_headers(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json == {"status": "ok", "database": "ok"}
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "SAMEORIGIN"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_listing_without_cover_photo_renders_placeholder(app, client):
    with app.app_context():
        owner = User(username="no-photo-agent", email="no-photo@example.com", password="test-password")
        db.session.add(owner)
        db.session.flush()
        listing = Listing(
            title="Home without photo", location="karen", description="A home",
            category="apartment", bedrooms="1 Bedroom", pricing=35000, user=owner,
        )
        db.session.add(listing)
        db.session.commit()
        listing_id = listing.id

    response = client.get(f"/listing/{listing_id}")
    assert response.status_code == 200
    assert b"Property placeholder" in response.data
