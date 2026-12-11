import os

from app import create_app, db
from app.models import Booking, Image, Listing, Timeslot, User


app = create_app(os.environ.get("APP_ENV", "development"))


@app.shell_context_processor
def make_shell_context():
    return {
        "app": app,
        "db": db,
        "User": User,
        "Listing": Listing,
        "Booking": Booking,
        "Timeslot": Timeslot,
        "Image": Image,
    }


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
