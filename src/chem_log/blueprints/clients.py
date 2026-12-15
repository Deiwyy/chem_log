from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_wtf import FlaskForm

from chem_log.forms import ClientsForm
from chem_log.models import Client


bp = Blueprint("clients", __name__)


@bp.route("/")
def index():
    clients = Client.select().where(
        Client.removed == False
    ).order_by(Client.name)

    delete_form = FlaskForm()

    return render_template(
        "clients/list.html",
        clients=clients,
        delete_form=delete_form
    )


@bp.route("/edit", defaults={"client_id": None}, methods=["GET", "POST"])
@bp.route("/edit/<int:client_id>", methods=["GET", "POST"])
def edit(client_id):
    client = Client.get_or_none(
        Client.id == client_id
    ) if client_id else None

    if client_id and not client:
        abort(404)

    form = ClientsForm(obj=client)

    if form.validate_on_submit():
        if not client:
            client = Client()

        form.populate_obj(client)
        client.save()

        flash("Klient zapisany!", "success")
        return redirect(url_for("clients.index"))

    return render_template("clients/form.html", form=form, client=client)


@bp.route("/delete/<int:client_id>", methods=["POST"])
def delete(client_id):
    client = Client.get_or_none(
        (Client.id == client_id) & (Client.removed == False)
    )

    if not client:
        abort(404)

    client.removed = True
    client.save()

    flash("Klient usunięty!", "success")
    return redirect(url_for("clients.index"))