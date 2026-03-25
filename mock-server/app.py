import json
from flask import Flask, request, jsonify, abort

from functools import lru_cache

app = Flask(__name__)

DATA_FILE = "data/customers.json"

# -----------------------
# Cache
# ----------------------------
@lru_cache(maxsize=1)


# -------------------------------
# Utility: Load Data
# -------------------------------
def load_customers():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        app.logger.error(f"Error loading data: {e}")
        return []


# -------------------------------
# Utility: Pagination
# -------------------------------
def paginate(data, page, limit):
    total = len(data)
    start = (page - 1) * limit
    end = start + limit

    return {
        "data": data[start:end],
        "total": total,
        "page": page,
        "limit": limit
    }


# -------------------------------
# Health Check
# -------------------------------
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


# -------------------------------
# Get All Customers (Paginated)
# -------------------------------
@app.route("/api/customers", methods=["GET"])
def get_customers():
    customers = load_customers()

    # Query params
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
        app.logger.info(f"Serving page={page}, limit={limit}")
    except ValueError:
        return jsonify({"error": "Invalid pagination params"}), 400

    if page <= 0 or limit <= 0:
        return jsonify({"error": "page and limit must be positive"}), 400

    return jsonify(paginate(customers, page, limit)), 200


# -------------------------------
# Get Single Customer
# -------------------------------
@app.route("/api/customers/<customer_id>", methods=["GET"])
def get_customer(customer_id):
    customers = load_customers()

    customer = next(
        (c for c in customers if c["customer_id"] == customer_id),
        None
    )

    if not customer:
        return jsonify({"error": "Customer not found"}), 404

    return jsonify(customer), 200


# -------------------------------
# Entry Point
# -------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)