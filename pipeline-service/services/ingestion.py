from sqlalchemy.dialects.postgresql import insert
from models.customer import Customer
from datetime import datetime
import requests

import os

FLASK_BASE_URL = os.getenv("FLASK_BASE_URL") + "/api/customers"

import time


def fetch_all_customers(retries=3, delay=2):
    for attempt in range(retries):
        try:
            all_customers = []
            page = 1
            limit = 10

            while True:
                response = requests.get(
                    FLASK_BASE_URL,
                    params={"page": page, "limit": limit},
                    timeout=5
                )

                response.raise_for_status()

                data = response.json()
                customers = data.get("data", [])

                if not customers:
                    break

                all_customers.extend(customers)

                if len(customers) < limit:
                    break

                page += 1

            return all_customers

        except Exception as e:
            if attempt == retries - 1:
                raise e
            time.sleep(delay)


def transform_customer(c: dict):
    return {
        **c,
        "date_of_birth": datetime.fromisoformat(c["date_of_birth"]).date()
        if c.get("date_of_birth") else None,
        "created_at": datetime.fromisoformat(c["created_at"])
        if c.get("created_at") else None,
    }


def upsert_customers(db, customers: list):
    if not customers:
        return {"inserted": 0, "updated": 0, "processed": 0}

    transformed = [transform_customer(c) for c in customers]

    stmt = insert(Customer).values(transformed)

    update_columns = {
        col.name: getattr(stmt.excluded, col.name)
        for col in Customer.__table__.columns
        if col.name != "customer_id"
    }

    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_=update_columns
    )

    result = db.execute(stmt)
    db.commit()

    return {
        "processed": len(transformed)
  #      "inserted": "unknown (bulk op)",
  #      "updated": "unknown (bulk op)"
    }