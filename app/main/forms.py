from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField, IntegerField, DateField, TimeField, TextAreaField, MultipleFileField
from wtforms.validators import DataRequired, Email, NumberRange, Regexp
from ..models import User, Booking
from flask_wtf.file import FileField, FileAllowed
from wtforms import ValidationError


class ListingForm(FlaskForm):
    # images = MultipleFileField('Upload a few images',validators=[FileAllowed(['jpg', 'png']), DataRequired()])
    title = StringField('Title',validators =[DataRequired()])
    location = SelectField('Neighbourhood', choices=[('eastleigh', 'Eastleigh'), ('karen', 'Karen'),
                                                     ('kileleshwa', 'Kileleshwa'), ('Langata', 'Langata'),
                                                     ('lavington', 'Lavington'), ('muthaiga', 'Muthaiga'),
                                                     ('ngara', 'Ngara'), ('runda', 'Runda'), ('donholm', 'Donholm'),
                                                     ('south-B', 'South-B'), ('south-C', 'South-C'),
                                                     ('upperhill', 'Upperhill'), ('westlands', 'Westlands')])
    category = SelectField('Type', validators=[DataRequired()], choices=[('apartment', 'Apartment'),
                                                                    ('bungalow', 'Bungalow'),
                                                                    ('maisonette', 'Maisonette')])
    bedrooms = SelectField('Size', validators=[DataRequired()], choices=[('bedsitter', 'Bedsitter'), ('1 Bedroom', '1 Bedroom'),
                                                                   ('2 Bedroom', '2 Bedroom'), ('3 Bedroom', '3 Bedroom'),
                                                                   ('4 Bedroom', '4 Bedroom')])
    pricing = IntegerField('Price (KES)', validators=[DataRequired(), NumberRange(min=1, message='Price must be greater than zero.')])
    description = TextAreaField('Description', validators=[DataRequired()])
    # view_date = DateField('Date', validators=[DataRequired()])
    # view_start_time = TimeField('From', validators=[DataRequired()])
    # view_end_time = TimeField('To', validators=[DataRequired()])
    submit = SubmitField('Next')


class BookingForm(FlaskForm):
    email = StringField('Your Email Address',validators=[DataRequired(),Email()])
    contact = StringField('Your Contact', validators=[DataRequired(), Regexp(r'^[0-9+()\s-]{7,20}
    name = StringField('Your name',validators =[DataRequired()])
    submit = SubmitField('Book')



class UpdateProfile(FlaskForm):
    bio = TextAreaField('Write something about yourself',validators=[DataRequired()])
    submit = SubmitField('Submit')

class TestForm(FlaskForm):
    submit = SubmitField('Add Time')
, message='Enter a valid phone number.')])
    name = StringField('Your name',validators =[DataRequired()])
    submit = SubmitField('Book')



class UpdateProfile(FlaskForm):
    bio = TextAreaField('Write something about yourself',validators=[DataRequired()])
    submit = SubmitField('Submit')

class TestForm(FlaskForm):
    submit = SubmitField('Add Time')
