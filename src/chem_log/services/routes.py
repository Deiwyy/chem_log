import requests

from chem_log.models import Setting



class RouteResolver:

    API_URL = "https://routes.googleapis.com/directions/v2:computeRoutes"
    MAX_ADDRESSES = 27

    def __init__(self):
        setting = Setting.get_or_none(
            Setting.key == "google_maps_api_key"
        )

        self.API_KEY = setting.value if setting else None

        if not self.API_KEY:
            raise ValueError("Brak kluczu API - Dodaj w ustawieniach")

        self.addresses = []

    # --------------------------------------------------
    # Address management
    # --------------------------------------------------

    def add(self, address, position=None):
        """Add an address at a specific position (1-based)."""

        address = address.strip()

        if not address:
            raise ValueError("Adres nie może być pusty.")

        if len(self.addresses) >= self.MAX_ADDRESSES:
            raise ValueError("Osiągnięto maksymalną liczbę adresów.")

        if position is None:
            self.addresses.append(address)
        else:
            if not 1 <= position <= len(self.addresses) + 1:
                raise ValueError("Nieprawidłowa pozycja.")

            self.addresses.insert(position - 1, address)

        return self

    def remove(self, position):
        """Remove an address by its position (1-based)."""

        if not 1 <= position <= len(self.addresses):
            raise ValueError("Nieprawidłowa pozycja.")

        return self.addresses.pop(position - 1)

    def move(self, old_position, new_position):
        """Move an address to another position (1-based)."""

        if not 1 <= old_position <= len(self.addresses):
            raise ValueError("Nieprawidłowa pozycja źródłowa.")

        if not 1 <= new_position <= len(self.addresses):
            raise ValueError("Nieprawidłowa pozycja docelowa.")

        address = self.addresses.pop(old_position - 1)
        self.addresses.insert(new_position - 1, address)

        return self

    def clear(self):
        """Remove all addresses."""

        self.addresses.clear()

    def get_addresses(self):
        """Return addresses with their current positions."""

        return [
            {
                "position": index,
                "address": address,
            }
            for index, address in enumerate(self.addresses, start=1)
        ]

    # --------------------------------------------------
    # Google Maps routing
    # --------------------------------------------------

    def generate(self):
        """Calculate the complete driving route."""

        if len(self.addresses) < 2:
            raise ValueError("Potrzebne są minimum 2 adresy.")

        payload = {
            "origin": {
                "address": self.addresses[0]
            },
            "destination": {
                "address": self.addresses[-1]
            },
            "travelMode": "DRIVE",
            "routingPreference": "TRAFFIC_UNAWARE",
        }

        if len(self.addresses) > 2:
            payload["intermediates"] = [
                {"address": address}
                for address in self.addresses[1:-1]
            ]

        response = requests.post(
            self.API_URL,
            headers={
                "Content-Type": "application/json",
                "X-Goog-Api-Key": self.API_KEY,
                "X-Goog-FieldMask": (
                    "routes.distanceMeters,"
                    "routes.duration,"
                    "routes.legs.distanceMeters,"
                    "routes.legs.duration"
                ),
            },
            json=payload,
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        if not data.get("routes"):
            raise ValueError("Nie znaleziono trasy.")

        route = data["routes"][0]

        return {
            "addresses": self.get_addresses(),
            "distance_km": round(
                route["distanceMeters"] / 1000, 2
            ),
            "duration_seconds": int(
                route["duration"].removesuffix("s")
            ),
            "legs": [
                {
                    "from": self.addresses[index],
                    "to": self.addresses[index + 1],
                    "distance_km": round(
                        leg["distanceMeters"] / 1000, 2
                    ),
                    "duration_seconds": int(
                        leg["duration"].removesuffix("s")
                    ),
                }
                for index, leg in enumerate(route["legs"])
            ],
        }
