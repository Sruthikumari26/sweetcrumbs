
from flask import Flask, jsonify, request
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "http://localhost",
                "http://127.0.0.1"
            ]
        }
    }
)

PRODUCT_API = "http://127.0.0.1:5001/products"

# Temporary cart storage
cart = []


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "Cart Service is healthy"
    }), 200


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
        return jsonify({
            "error": "product_id is required"
        }), 400

    product_id = data["product_id"]
    quantity = data.get("quantity", 1)

    # Validate product ID
    if (
        not isinstance(product_id, int)
        or isinstance(product_id, bool)
        or product_id <= 0
    ):
        return jsonify({
            "error": "Invalid product_id"
        }), 400

    # Validate quantity
    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
    ):
        return jsonify({
            "error": "Quantity must be a positive integer"
        }), 400

    # Communicate with Product Service
    try:
        response = requests.get(
            f"{PRODUCT_API}/{product_id}",
            timeout=5
        )

        response.raise_for_status()
        product = response.json()

    except requests.HTTPError as error:

        # Product does not exist
        if (
            error.response is not None
            and error.response.status_code == 404
        ):
            return jsonify({
                "error": "Product not found"
            }), 404

        # Other HTTP errors
        return jsonify({
            "error": "Product Service returned an error"
        }), 502

    except requests.RequestException:
        return jsonify({
            "error": "Product Service is unavailable"
        }), 503

    # Check whether product is available
    if not product.get("available", False):
        return jsonify({
            "error": "Product is not available"
        }), 400

    # Check whether product already exists in cart
    for item in cart:

        if item["id"] == product_id:

            item["quantity"] += quantity
            break

    else:
        cart.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": quantity
        })

    return jsonify({
        "message": "Product added to cart",
        "cart": cart
    }), 201


@app.route("/cart/remove/<int:product_id>", methods=["DELETE"])
def remove_from_cart(product_id):

    global cart

    cart = [
        item for item in cart
        if item["id"] != product_id
    ]

    return jsonify({
        "message": "Product removed from cart",
        "cart": cart
    }), 200


@app.route("/cart/clear", methods=["DELETE"])
def clear_cart():

    cart.clear()

    return jsonify({
        "message": "Cart cleared successfully"
    }), 200


@app.route("/cart/update/<int:product_id>", methods=["PUT"])
def update_cart_quantity(product_id):

    data = request.get_json()

    if not data or "quantity" not in data:
        return jsonify({
            "error": "quantity is required"
        }), 400

    quantity = data["quantity"]

    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
    ):
        return jsonify({
            "error": "Quantity must be a positive integer"
        }), 400

    for item in cart:
        if item["id"] == product_id:
            item["quantity"] = quantity

            return jsonify({
                "message": "Cart quantity updated",
                "cart": cart
            }), 200

    return jsonify({
        "error": "Product not found in cart"
    }), 404


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5002,
        debug=True
    )
