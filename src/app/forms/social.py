from flask_wtf import FlaskForm
from wtforms import BooleanField, HiddenField, IntegerField, StringField, TextAreaField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Regexp


class AddContactForm(FlaskForm):
    code = HiddenField(validators=[DataRequired(), Regexp(r"^SL-[A-F0-9]{12}$")])
    confirm = BooleanField(
        "Sí, vull afegir aquest contacte", validators=[DataRequired("Confirma que el vols afegir.")]
    )


class RemoveContactForm(FlaskForm):
    confirm = BooleanField(
        "Sí, vull eliminar aquest contacte",
        validators=[DataRequired("Confirma que el vols eliminar.")],
    )


class StartConversationForm(FlaskForm):
    pass


class MessageForm(FlaskForm):
    body = TextAreaField(
        "Escriu un missatge",
        validators=[
            DataRequired("Escriu un missatge."),
            Length(max=2000, message="El missatge pot tenir fins a 2000 caràcters."),
        ],
    )
    submission_key = HiddenField(validators=[DataRequired(), Regexp(r"^[a-f0-9]{32}$")])


class ReadMessagesForm(FlaskForm):
    through_id = IntegerField(validators=[InputRequired(), NumberRange(min=0)])


class FindContactForm(FlaskForm):
    code = StringField(
        "Codi SeniorLife", validators=[DataRequired("Escriu el codi del contacte."), Length(max=15)]
    )
