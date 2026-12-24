
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

cakes = [
    {
        "id": 1,
        "name": "Chocolate Truffle Cake",
        "price": 650,
        "category": "Chocolate",
        "available": True
    },
    {
        "id": 2,
        "name": "Strawberry Cake",
        "price": 750,
        "category": "Fruit",
        "available": True
    },
    {
        "id": 3,
        "name": "Vanilla Cake",
        "price": 550,
        "category": "Vanilla",
        "available": True
    },
    {
        "id": 4,
        "name": "Black Forest Cake",
        "price": 850,
        "category": "Chocolate",
        "available": True
    }
]


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/products", methods=["GET"])
def get_products():
    return jsonify(cakes), 200


@app.route("/products/<int:cake_id>", methods=["GET"])
def get_product(cake_id):
    for cake in cakes:
        if cake["id"] == cake_id:
            return jsonify(cake), 200

    return jsonify({"error": "Cake not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
