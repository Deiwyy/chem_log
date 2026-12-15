from flask import (
    Blueprint, render_template, redirect,
    url_for, flash, abort
)
from flask_wtf import FlaskForm

from chem_log.forms import AddressesForm
from chem_log.models import Address, Client


bp = Blueprint("addresses", __name__)


@bp.route("/")
def index():
    addresses = (
        Address
        .select(Address, Client)
        .join(Client)
        .where(Address.removed == False)
        .order_by(Client.name, Address.name)
    )

    delete_form = FlaskForm()

    return render_template(
        "addresses/list.html",
        addresses=addresses,
        delete_form=delete_form
    )


@bp.route("/edit", defaults={"address_id": None}, methods=["GET", "POST"])
@bp.route("/edit/<int:address_id>", methods=["GET", "POST"])
def edit(address_id):
    address = Address.get_or_none(
        (Address.id == address_id) &
        (Address.removed == False)
    ) if address_id else None

    if address_id and not address:
        abort(404)

    clients_query = Client.select().where(
        Client.removed == False
    )

    if address:
        clients_query = Client.select().where(
            (Client.removed == False) |
            (Client.id == address.client_id)
        )

    clients = list(clients_query.order_by(Client.name))

    form = AddressesForm(obj=address)

    form.client_id.choices = [
        ("", "Wybierz klienta")
    ] + [
        (
            str(client.id),
            f"{client.name} (usunięty)" if client.removed else client.name
        )
        for client in clients
    ]

    if form.validate_on_submit():
        if not address:
            address = Address()

        form.populate_obj(address)

        if not form.paid_per_project.data:
            address.project_wage = None

        address.save()

        flash("Adres zapisany!", "success")
        return redirect(url_for("addresses.index"))

    return render_template(
        "addresses/form.html",
        form=form,
        address=address
    )

@bp.route("/delete/<int:address_id>", methods=["POST"])
def delete(address_id):
    address = Address.get_or_none(
        (Address.id == address_id) &
        (Address.removed == False)
    )

    if not address:
        abort(404)

    address.removed = True
    address.save()

    flash("Adres usunięty!", "success")
    return redirect(url_for("addresses.index"))