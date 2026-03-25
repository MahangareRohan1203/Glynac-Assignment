import logging
from sqlalchemy import text
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal, engine, Base
from models.customer import Customer
from services.ingestion import fetch_all_customers, upsert_customers

app = FastAPI()

# Create tables
Base.metadata.create_all(bind=engine)


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#--------------------------------
# Logging
# -------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

# -------------------------------
# Health Check
# -------------------------------

@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "database": "connected"
        }
    except Exception:
        raise HTTPException(status_code=500, detail="Database not reachable")


# -------------------------------
# Ingest Data
# -------------------------------
@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    try:
        logger.info("Starting ingestion")
        customers = fetch_all_customers()
        result = upsert_customers(db, customers)

        logger.info(f"Ingestion complete: {result}")

        return {
            "status": "success",
            **result
        }
    
    except Exception as e:
        logger.error("Ingestion failed", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------------
# Get Customers (Paginated)
# -------------------------------
@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    offset = (page - 1) * limit

    customers = db.query(Customer).offset(offset).limit(limit).all()
    total = db.query(Customer).count()

    return {
        "data": [serialize(c) for c in customers],
        "total": total,
        "page": page,
        "limit": limit
    }


# -------------------------------
# Get Single Customer
# -------------------------------
@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return customer

# ---------------------------------------
# Serialize the customer data
# ---------------------------------------
def serialize(customer):
    return {
        "customer_id": customer.customer_id,
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "phone": customer.phone,
        "address": customer.address,
        "date_of_birth": str(customer.date_of_birth),
        "account_balance": float(customer.account_balance),
        "created_at": str(customer.created_at)
    }