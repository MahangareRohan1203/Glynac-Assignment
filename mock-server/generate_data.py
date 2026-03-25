import json
import random
from datetime import datetime, timedelta

OUTPUT_FILE = "data/customers.json"


FIRST_NAMES = ["Rohan", "Amit", "Priya", "Sneha", "Rahul", "Ankit", "Neha", "Pooja"]
LAST_NAMES = ["Sharma", "Patil", "Verma", "Gupta", "Reddy", "Nair", "Kumar"]
CITIES = ["Bangalore", "Mumbai", "Delhi", "Pune", "Chennai", "Hyderabad"]


def random_date(start_year=1980, end_year=2000):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return (start + timedelta(days=random_days)).date().isoformat()


def random_timestamp():
    start = datetime(2023, 1, 1)
    delta = datetime.now() - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return (start + timedelta(seconds=random_seconds)).isoformat()


def generate_customers(n=25):
    customers = []

    for i in range(1, n + 1):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)

        customer = {
            "customer_id": f"CUST{i:03}",
            "first_name": first_name,
            "last_name": last_name,
            "email": f"{first_name.lower()}{i}@example.com",
            "phone": f"9{random.randint(100000000, 999999999)}",
            "address": random.choice(CITIES),
            "date_of_birth": random_date(),
            "account_balance": round(random.uniform(1000, 50000), 2),
            "created_at": random_timestamp()
        }

        customers.append(customer)

    return customers


def write_to_file():
    data = generate_customers(25)

    with open(OUTPUT_FILE, "w") as f:
        json.dump(data, f, indent=2)

    print(f"Generated {len(data)} customers in {OUTPUT_FILE}")


if __name__ == "__main__":
    write_to_file()