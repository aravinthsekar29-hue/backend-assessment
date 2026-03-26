from flask import Flask, jsonify, request
import json

app = Flask(__name__)

with open("data/customers.json") as f:
    customers = json.load(f)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/customers")
def get_customers():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 10))

    start = (page - 1) * limit
    end = start + limit

    return {
        "data": customers[start:end],
        "total": len(customers),
        "page": page,
        "limit": limit
    }

@app.get("/api/customers/<customer_id>")
def get_customer(customer_id):
    for c in customers:
        if c["customer_id"] == customer_id:
            return c
    return {"error": "Not found"}, 404

app.run(host="0.0.0.0", port=5000)