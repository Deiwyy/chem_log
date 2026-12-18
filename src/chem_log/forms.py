from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, IntegerField, TextAreaField, SelectField, BooleanField, DecimalField, HiddenField, DateField, PasswordField
from wtforms.validators import (
    Optional, Length, Email, DataRequired, NumberRange, ValidationError
)


class SettingsForm(FlaskForm):
    home_address = StringField(
        "Ulica i numer domu",
        validators=[
            Optional(),
            Length(max=255, message="Maksymalna długość to 255 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. Przykładowa 12"
        }
    )

    home_postcode = StringField(
        "Kod pocztowy",
        validators=[
            Optional(),
            Length(max=20, message="Maksymalna długość to 20 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. 2611 AB"
        }
    )

    home_city = StringField(
        "Miasto",
        validators=[
            Optional(),
            Length(max=100, message="Maksymalna długość to 100 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. Delft"
        }
    )

    google_maps_api_key = StringField(
        "Klucz", 
        validators=[Optional()],
        render_kw={
            "class": "form-control",
            "placeholder": "klucz."
        }
    )

    submit = SubmitField(
        "Zapisz ustawienia",
        render_kw={"class": "btn btn-primary"}
    )


class ClientsForm(FlaskForm):
    id = IntegerField(
        validators=[Optional()],
        render_kw={"class": "d-none"}
    )

    name = StringField(
        "Nazwa firmy",
        validators=[
            DataRequired(message="Podaj nazwę firmy."),
            Length(max=255, message="Maksymalna długość to 255 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. ChemiaPro"
        }
    )

    contact_person = StringField(
        "Os. kontaktowa",
        validators=[
            Optional(),
            Length(max=255, message="Maksymalna długość to 255 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. Karina Kaprol"
        }
    )

    phone = StringField(
        "Nr telefonu",
        validators=[
            Optional(),
            Length(max=50, message="Maksymalna długość to 50 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. 0-700 200 200"
        }
    )

    email = StringField(
        "Adres email",
        validators=[
            Optional(),
            Email(message="Podaj prawidłowy adres email."),
            Length(max=255, message="Maksymalna długość to 255 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. contact@chemiapro.nl"
        }
    )

    vat_number = StringField(
        "Nr VAT / BTW",
        validators=[
            DataRequired(message="Podaj numer VAT."),
            Length(min=14, max=14, message="Numer VAT musi mieć dokładnie 14 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "NL123456789B01"
        }
    )

    kvk_number = StringField(
        "Nr KVK",
        validators=[
            DataRequired(message="Podaj numer KVK."),
            Length(min=8, max=8, message="Numer KVK musi mieć dokładnie 8 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "12345678"
        }
    )

    notes = TextAreaField(
        "Dodatkowe informacje",
        validators=[Optional()],
        render_kw={
            "class": "form-control",
            "placeholder": "Nie dzwonić po 20:00..."
        }
    )

    submit = SubmitField(
        "Zapisz klienta",
        render_kw={"class": "btn btn-primary"}
    )


class AddressesForm(FlaskForm):
    client_id = SelectField(
        "Klient",
        coerce=lambda value: int(value) if value else None,
        validators=[
            DataRequired(message="Wybierz klienta.")
        ],
        render_kw={
            "class": "form-select"
        }
    )

    name = StringField(
        "Nazwa miejsca",
        validators=[
            DataRequired(message="Podaj nazwę miejsca."),
            Length(max=255, message="Maksymalna długość to 255 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. Biuro główne"
        }
    )

    address = StringField(
        "Ulica i numer domu",
        validators=[
            DataRequired(message="Podaj adres."),
            Length(max=255, message="Maksymalna długość to 255 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. Przykładowa 12"
        }
    )

    postcode = StringField(
        "Kod pocztowy",
        validators=[
            DataRequired(message="Podaj kod pocztowy."),
            Length(max=20, message="Maksymalna długość to 20 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. 2611 AB"
        }
    )

    city = StringField(
        "Miasto",
        validators=[
            DataRequired(message="Podaj miasto."),
            Length(max=100, message="Maksymalna długość to 100 znaków.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. Delft"
        }
    )

    hourly_wage = DecimalField(
        "Stawka godzinowa (€)",
        places=2,
        validators=[
            Optional(),
            NumberRange(min=0, message="Stawka nie może być ujemna.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. 25.00",
            "step": "0.01",
            "min": "0"
        }
    )

    paid_per_project = BooleanField(
        "Rozliczenie za projekt",
        render_kw={
            "class": "form-check-input"
        }
    )

    project_wage = DecimalField(
        "Stawka za projekt (€)",
        places=2,
        validators=[
            Optional(),
            NumberRange(min=0, message="Stawka nie może być ujemna.")
        ],
        render_kw={
            "class": "form-control",
            "placeholder": "Np. 150.00",
            "step": "0.01",
            "min": "0"
        }
    )

    submit = SubmitField(
        "Zapisz adres",
        render_kw={
            "class": "btn btn-primary"
        }
    )

    def validate_project_wage(self, field):
        if self.paid_per_project.data and field.data is None:
            raise ValidationError("Podaj stawkę za projekt.")


class HourEntryForm(FlaskForm):
    address_id = SelectField(
        "Miejsce pracy",
        coerce=int,
        validators=[DataRequired()]
    )

    work_date = DateField(
        "Data",
        format="%Y-%m-%d",
        validators=[DataRequired()]
    )

    hours = IntegerField(
        "Godziny",
        default=0,
        validators=[
            Optional(),
            NumberRange(min=0)
        ]
    )

    minutes = IntegerField(
        "Minuty",
        default=0,
        validators=[
            Optional(),
            NumberRange(min=0, max=59)
        ]
    )

    notes = TextAreaField(
        "Notatki",
        validators=[Optional()]
    )

    address_id = SelectField(
        "Miejsce pracy",
        coerce=int,
        validators=[DataRequired()]
    )

    work_date = DateField(
        "Data",
        format="%Y-%m-%d",
        widget=HiddenField(),
        validators=[DataRequired()]
    )

    hours = IntegerField(
        "Godziny",
        default=0,
        validators=[
            Optional(),
            NumberRange(min=0)
        ]
    )

    minutes = IntegerField(
        "Minuty",
        default=0,
        validators=[
            Optional(),
            NumberRange(min=0, max=59)
        ]
    )

    notes = TextAreaField(
        "Notatki",
        validators=[Optional()]
    )