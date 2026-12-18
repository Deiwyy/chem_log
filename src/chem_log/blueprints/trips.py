import requests

from flask import Blueprint, jsonify, request

from chem_log.services.routes import RouteResolver


bp = Blueprint("trips", __name__)


@bp.route("/", methods=["POST"])
def index():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON payload."}), 400

    addresses = data.get("addresses")

    if not isinstance(addresses, list) or len(addresses) < 2:
        return jsonify({"error": "Minimum 2 addresses required."}), 400

    try:
        rr = RouteResolver()

        for address in addresses:
            if not isinstance(address, str):
                return jsonify({"error": "Invalid address."}), 400

            rr.add(address)

        route = rr.generate()

        return jsonify(route)

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except requests.RequestException:
        return jsonify({"error": "Google Maps API request failed."}), 502
