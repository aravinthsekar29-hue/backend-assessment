import requests
from sqlalchemy.orm import Session
from models.customer import Customer
from datetime import datetime
from decimal import Decimal

FLASK_URL = "http://mock-server:5000/api/customers"

def ingest_data(db: Session):
    page = 1
    limit = 10
    total_processed = 0

    while True:
        response = requests.get(FLASK_URL, params={"page": page, "limit": limit})
        result = response.json()

        customers = result.get("data", [])

        if not customers:
            break

        for c in customers:
            try:
                # ✅ Safe conversions
                if c.get("date_of_birth"):
                    c["date_of_birth"] = datetime.strptime(c["date_of_birth"], "%Y-%m-%d").date()

                if c.get("created_at"):
                    c["created_at"] = datetime.fromisoformat(c["created_at"])

                if c.get("account_balance") is not None:
                    c["account_balance"] = Decimal(str(c["account_balance"]))

                existing = db.query(Customer).filter_by(customer_id=c["customer_id"]).first()

                if existing:
                    for key, value in c.items():
                        setattr(existing, key, value)
                else:
                    db.add(Customer(**c))

            except Exception as e:
                print("❌ ERROR processing record:", c)
                print("❌ ERROR:", e)

        try:
            db.commit()
        except Exception as e:
            db.rollback()
            print("❌ DB COMMIT ERROR:", e)

        total_processed += len(customers)
        page += 1

    return total_processed