"""Separate fictional review database; never replaces the ordinary local demo.

Run with python -m scripts.run_medication_demo. New sample data starts yesterday
so elapsed medication can be demonstrated immediately with the real clock today.
Existing rows, prescriptions and intake results are preserved on every restart.
"""

import secrets
from datetime import timedelta
from pathlib import Path

from flask_migrate import upgrade

from scripts.seed_clinical import seed_clinical_samples
from scripts.seed_demo import seed_demo
from scripts.seed_social import seed_social
from src.app import create_app
from src.app.interfaces.clock import SystemClock


class SampleHistoryClock:
    def __init__(self):
        self.at = SystemClock().now() - timedelta(days=1)

    def now(self):
        return self.at


def main():
    target = Path(__file__).resolve().parents[1] / "instance" / "medication-review.sqlite"
    app = create_app(
        {
            "SECRET_KEY": secrets.token_hex(32),
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + target.as_posix(),
            "SESSION_COOKIE_NAME": "seniorlife_medication_review",
        }
    )
    with app.app_context():
        upgrade()
    services = app.extensions["seniorlife"]
    seed_demo(services["sessions"], SampleHistoryClock())
    seed_clinical_samples(services["sessions"], SampleHistoryClock())
    seed_social(services["sessions"], SampleHistoryClock())
    print("Separate fictional medication demo:", target)
    print("Patient B / doctor B; real clock, approval sample from yesterday.")
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
