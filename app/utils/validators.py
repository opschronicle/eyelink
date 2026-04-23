from flask_security import RegisterFormV2
from wtforms import StringField
from wtforms.validators import DataRequired, Length


class ExtendedRegisterForm(RegisterFormV2):
    name = StringField("Name", validators=[DataRequired(), Length(1, 100)])
