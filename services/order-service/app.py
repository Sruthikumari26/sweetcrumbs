
from flask import Flask, jsonify, request
from flask_cors import CORS
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Temporary order storage
orders = []


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "Order Service is healthy"
    }), 200


@app.route("/orders", methods=["GET"])
def get_orders():
    return jsonify({
        "orders": orders
    }), 200


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json()

    if not data or "items" not in data:
        return jsonify({
            "error": "Order items are required"
        }), 400

    items = data["items"]

    if not isinstance(items, list) or not items:
        return jsonify({
            "error": "Items must be a non-empty list"
        }), 400

    total = 0

    for item in items:
        if not all(key in item for key in ["name", "price", "quantity"]):
            return jsonify({
                "error": "Each item needs name, price and quantity"
            }), 400

        if (
            not isinstance(item["price"], (int, float))
            or isinstance(item["price"], bool)
            or item["price"] < 0
            or not isinstance(item["quantity"], int)
            or isinstance(item["quantity"], bool)
            or item["quantity"] <= 0
        ):
            return jsonify({
                "error": "Invalid price or quantity"
            }), 400

        total += item["price"] * item["quantity"]

    order = {
        "order_id": str(uuid.uuid4())[:8],
        "items": items,
        "total": total,
        "status": "Order Placed",
        "created_at": datetime.now().isoformat()
    }

    orders.append(order)

    return jsonify({
        "message": "Order created successfully",
        "order": order
    }), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=True)
