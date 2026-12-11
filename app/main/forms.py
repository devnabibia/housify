from flask_wtf import FlaskForm
from wtforms import IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, NumberRange, Regexp


class ListingForm(FlaskForm):
    title = StringField("Property title", validators=[DataRequired()])
    location = SelectField(
        "Neighbourhood",
        choices=[
            ("eastleigh", "Eastleigh"), ("karen", "Karen"),
            ("kileleshwa", "Kileleshwa"), ("langata", "Langata"),
            ("lavington", "Lavington"), ("muthaiga", "Muthaiga"),
            ("ngara", "Ngara"), ("runda", "Runda"),
            ("donholm", "Donholm"), ("south-B", "South B"),
            ("south-C", "South C"), ("upperhill", "Upper Hill"),
            ("westlands", "Westlands"),
        ],
    )
    category = SelectField(
        "Property type",
        validators=[DataRequired()],
        choices=[
            ("apartment", "Apartment"),
            ("bungalow", "Bungalow"),
            ("maisonette", "Maisonette"),
        ],
    )
    bedrooms = SelectField(
        "Bedrooms",
        validators=[DataRequired()],
        choices=[
            ("bedsitter", "Bedsitter"), ("1 Bedroom", "1 Bedroom"),
            ("2 Bedroom", "2 Bedrooms"), ("3 Bedroom", "3 Bedrooms"),
            ("4 Bedroom", "4 Bedrooms"),
        ],
    )
    pricing = IntegerField(
        "Price (KES)",
        validators=[
            DataRequired(),
            NumberRange(min=1, message="Price must be greater than zero."),
        ],
    )
    description = TextAreaField("Description", validators=[DataRequired()])
    submit = SubmitField("Continue")


class BookingForm(FlaskForm):
    name = StringField("Your name", validators=[DataRequired()])
    email = StringField("Your email address", validators=[DataRequired(), Email()])
    contact = StringField(
        "Your phone number",
        validators=[
            DataRequired(),
            Regexp(
                r"^[0-9+() -]{7,20}$",
                message="Enter a valid phone number.",
            ),
        ],
    )
    submit = SubmitField("Confirm viewing")


class UpdateProfile(FlaskForm):
    bio = TextAreaField("About you", validators=[DataRequired()])
    submit = SubmitField("Save profile")


class TestForm(FlaskForm):
    submit = SubmitField("Add viewing time")
