import datetime
from peewee import Model, CharField, TextField, DateTimeField, ForeignKeyField, BooleanField, DecimalField, DateField, IntegerField

from chem_log.database import db


class BaseModel(Model):
    class Meta:
        database = db


class TimestampedModel(BaseModel):
    created = DateTimeField(default=datetime.datetime.now)
    updated = DateTimeField(default=datetime.datetime.now)


class RemovableModel(BaseModel):
    removed = BooleanField(default=False)


class StandardModel(TimestampedModel, RemovableModel):
    pass


class DBInfoModel(BaseModel):
    created = DateTimeField(default=datetime.datetime.now)
    backed_up = DateTimeField(default=None, null=True)
    app_version = CharField(32, default="0.0.0")


class Setting(BaseModel):
    key = CharField(255, primary_key=True)
    value = CharField(255)


class Client(StandardModel):
    name = CharField(255)
    contact_person = CharField(255, default="", null=True)
    phone = CharField(50, default="", null=True)
    email = CharField(255, default="", null=True)
    notes = TextField(default="", null=True)
    kvk_number = CharField(50, default="")
    vat_number = CharField(50, default="")



class Address(StandardModel):
    client = ForeignKeyField(
        Client,
        backref="addresses",
        on_delete="RESTRICT",
        on_update="CASCADE"
    )

    name = CharField(255)
    address = CharField(255)
    postcode = CharField(20)
    city = CharField(100)

    hourly_wage = DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True
    )

    paid_per_project = BooleanField(default=False)

    project_wage = DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True
    )


class HourEntry(StandardModel):
    address = ForeignKeyField(
        Address,
        backref="hour_entries",
        on_delete="RESTRICT",
        on_update="CASCADE"
    )

    work_date = DateField(default=datetime.date.today)

    # Duration
    duration_minutes = IntegerField()

    # Wage snapshot
    hourly_wage = DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True
    )

    paid_per_project = BooleanField(default=False)

    project_wage = DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True
    )

    # Final calculated payment
    pay_total = DecimalField(
        max_digits=10,
        decimal_places=2
    )

    notes = TextField(default="")