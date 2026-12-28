
import os
import sqlite3
import uuid
import requests

from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS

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

DATABASE = "orders.db"

# SQL query constants
SELECT_ORDER_BY_ID = "SELECT * FROM orders WHERE order_id = ?"

CART_API = os.getenv(
    "CART_API_URL",
    "http://127.0.0.1:5002/cart"
)

ALLOWED_STATUSES = [
    "Order Placed",
    "Confirmed",
    "Preparing",
    "Delivered"
]


# Connect to SQLite database
def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# Create database tables
def initialize_database():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            total REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            product_id INTEGER,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        )
    """)

    connection.commit()
    connection.close()


# Convert database order into JSON
def format_order(connection, order):
    items = connection.execute(
        """
        SELECT product_id, name, price, quantity
        FROM order_items
        WHERE order_id = ?
        """,
        (order["order_id"],)
    ).fetchall()

    return {
        "order_id": order["order_id"],
        "items": [
            {
                "id": item["product_id"],
                "name": item["name"],
                "price": item["price"],
                "quantity": item["quantity"]
            }
            for item in items
        ],
        "total": order["total"],
        "status": order["status"],
        "created_at": order["created_at"]
    }


# Save an order and its items
def save_order(items):
    total = sum(
        item["price"] * item["quantity"]
        for item in items
    )

    order_id = str(uuid.uuid4())[:8]
    created_at = datetime.now().isoformat()

    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO orders
            (order_id, total, status, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (order_id, total, "Order Placed", created_at)
        )

        for item in items:
            connection.execute(
                """
                INSERT INTO order_items
                (order_id, product_id, name, price, quantity)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item.get("id", item.get("product_id")),
                    item["name"],
                    item["price"],
                    item["quantity"]
                )
            )

        connection.commit()

        order = connection.execute(
            SELECT_ORDER_BY_ID,
            (order_id,)
        ).fetchone()

        return format_order(connection, order)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Validate order items
def validate_items(items):
    if not isinstance(items, list) or not items:
        return False

    for item in items:
        if not isinstance(item, dict):
            return False

        if not all(
            key in item
            for key in ["name", "price", "quantity"]
        ):
            return False

        if (
            not isinstance(item["price"], (int, float))
            or isinstance(item["price"], bool)
            or item["price"] < 0
            or not isinstance(item["quantity"], int)
            or isinstance(item["quantity"], bool)
            or item["quantity"] <= 0
        ):
            return False

    return True


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "Order Service is healthy",
        "database": "SQLite"
    }), 200


@app.route("/orders", methods=["GET"])
def get_orders():
    connection = get_db_connection()

    orders = connection.execute(
        "SELECT * FROM orders ORDER BY created_at DESC"
    ).fetchall()

    result = [
        format_order(connection, order)
        for order in orders
    ]

    connection.close()

    return jsonify({"orders": result}), 200


@app.route("/orders/<order_id>", methods=["GET"])
def get_order(order_id):
    connection = get_db_connection()

    order = connection.execute(
        SELECT_ORDER_BY_ID,
        (order_id,)
    ).fetchone()

    if order is None:
        connection.close()
        return jsonify({"error": "Order not found"}), 404

    result = format_order(connection, order)
    connection.close()

    return jsonify({"order": result}), 200


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True)

    if not data or "items" not in data:
        return jsonify({
            "error": "Order items are required"
        }), 400

    items = data["items"]

    if not validate_items(items):
        return jsonify({
            "error": "Invalid order items"
        }), 400

    try:
        order = save_order(items)

        return jsonify({
            "message": "Order created successfully",
            "order": order
        }), 201

    except Exception:
        app.logger.exception("Failed to save order")
        return jsonify({
            "error": "Unable to save order"
        }), 500


@app.route("/orders/from-cart", methods=["POST"])
def create_order_from_cart():
    try:
        response = requests.get(CART_API, timeout=5)
        response.raise_for_status()
        cart_data = response.json()

    except requests.RequestException:
        return jsonify({
            "error": "Unable to connect to Cart Service"
        }), 503

    items = cart_data.get("items", [])

    if not validate_items(items):
        return jsonify({
            "error": "Your cart is empty or contains invalid items"
        }), 400

    try:
        order = save_order(items)

    except Exception:
        app.logger.exception("Failed to save cart order")
        return jsonify({
            "error": "Unable to save order"
        }), 500

    try:
        clear_response = requests.delete(
            CART_API + "/clear",
            timeout=5
        )
        clear_response.raise_for_status()

    except requests.RequestException:
        return jsonify({
            "message": "Order saved, but cart could not be cleared",
            "order": order
        }), 503

    return jsonify({
        "message": "Order placed successfully",
        "order": order
    }), 201


@app.route("/orders/<order_id>/status", methods=["PUT"])
def update_order_status(order_id):
    data = request.get_json(silent=True)

    if not data or "status" not in data:
        return jsonify({
            "error": "Order status is required"
        }), 400

    new_status = data["status"]

    if new_status not in ALLOWED_STATUSES:
        return jsonify({
            "error": "Invalid order status",
            "allowed_statuses": ALLOWED_STATUSES
        }), 400

    connection = get_db_connection()

    result = connection.execute(
        """
        UPDATE orders
        SET status = ?
        WHERE order_id = ?
        """,
        (new_status, order_id)
    )

    connection.commit()

    if result.rowcount == 0:
        connection.close()
        return jsonify({
            "error": "Order not found"
        }), 404

    order = connection.execute(
        SELECT_ORDER_BY_ID,
        (order_id,)
    ).fetchone()

    formatted_order = format_order(connection, order)
    connection.close()

    return jsonify({
        "message": "Order status updated successfully",
        "order": formatted_order
    }), 200


# Initialize database when application starts
initialize_database()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5003,
        debug=False
    )
<<<<<<< HEAD

=======
>>>>>>> d445dc1 (Fix SonarQube duplicate string issues)
