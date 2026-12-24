
from flask import Flask, jsonify, request
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

PRODUCT_API = "http://127.0.0.1:5001/products"

# Temporary cart storage
cart = []

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "Cart Service is healthy"}), 200


@app.route("/cart", methods=["GET"])
def get_cart():
    total = sum(
        item["price"] * item["quantity"]
        for item in cart
    )

    return jsonify({
        "items": cart,
        "total": total
    }), 200


@app.route("/cart/add", methods=["POST"])
def add_to_cart():
    data = request.get_json()

    if not data or "product_id" not in data:
        return jsonify({"error": "product_id is required"}), 400

    product_id = data["product_id"]

    # Get product details from Product Service
    response = requests.get(
        f"{PRODUCT_API}/{product_id}",
        timeout=5
    )

    if response.status_code != 200:
        return jsonify({"error": "Product not found"}), 404

    product = response.json()

    # Check whether product already exists in cart
    for item in cart:
        if item["id"] == product_id:
            item["quantity"] += 1
            break
    else:
        cart.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": 1
        })

    return jsonify({
        "message": "Product added to cart",
        "cart": cart
    }), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
