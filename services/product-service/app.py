
from flask import Flask, jsonify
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

# Reusable ingredient constants
BAKING_POWDER = "Baking powder"
ALL_PURPOSE_FLOUR = "All-purpose flour"
COCOA_POWDER = "Cocoa powder"
VANILLA_EXTRACT = "Vanilla extract"
SOY_SAUCE = "Soy sauce"

# Reusable category constants
FAST_FOOD = "Fast Food"
MAIN_COURSE = "Main Course"


# Complete vegetarian party food menu
products = [

    # ---------------- CAKES ----------------

    {
        "id": 1,
        "name": "Chocolate Truffle Cake",
        "price": 650,
        "category": "Cakes",
        "available": True,
        "vegetarian": True,
        "description": "A rich and moist eggless chocolate sponge layered with smooth chocolate ganache and finished with a glossy chocolate coating.",
        "ingredients": [ALL_PURPOSE_FLOUR, COCOA_POWDER, "Sugar", "Milk", "Butter", "Dark chocolate", "Fresh cream", BAKING_POWDER]
    },
    {
        "id": 2,
        "name": "Strawberry Cake",
        "price": 750,
        "category": "Cakes",
        "available": True,
        "vegetarian": True,
        "description": "A soft eggless vanilla sponge layered with fresh strawberry filling and light whipped cream.",
        "ingredients": [ALL_PURPOSE_FLOUR, "Sugar", "Milk", "Butter", "Fresh strawberries", "Whipping cream", VANILLA_EXTRACT, BAKING_POWDER]
    },
    {
        "id": 3,
        "name": "Vanilla Cake",
        "price": 550,
        "category": "Cakes",
        "available": True,
        "vegetarian": True,
        "description": "A light and fluffy eggless vanilla sponge covered with smooth vanilla buttercream.",
        "ingredients": [ALL_PURPOSE_FLOUR, "Sugar", "Milk", "Butter", VANILLA_EXTRACT, BAKING_POWDER, "Salt"]
    },
    {
        "id": 4,
        "name": "Black Forest Cake",
        "price": 850,
        "category": "Cakes",
        "available": True,
        "vegetarian": True,
        "description": "An eggless chocolate sponge layered with whipped cream and cherry filling, decorated with chocolate shavings.",
        "ingredients": [ALL_PURPOSE_FLOUR, COCOA_POWDER, "Sugar", "Milk", "Butter", "Whipping cream", "Cherries", "Chocolate shavings", BAKING_POWDER]
    },

    # ---------------- DESSERTS ----------------

    {
        "id": 5,
        "name": "Chocolate Brownie",
        "price": 120,
        "category": "Desserts",
        "available": True,
        "vegetarian": True,
        "description": "A rich, fudgy eggless chocolate brownie with a soft centre and delicious chocolate flavour.",
        "ingredients": ["Dark chocolate", ALL_PURPOSE_FLOUR, "Sugar", "Butter", COCOA_POWDER, "Milk", BAKING_POWDER]
    },
    {
        "id": 6,
        "name": "Chocolate Donut",
        "price": 90,
        "category": "Desserts",
        "available": True,
        "vegetarian": True,
        "description": "A soft eggless donut covered with smooth chocolate glaze.",
        "ingredients": [ALL_PURPOSE_FLOUR, "Milk", "Sugar", "Butter", "Yeast", "Chocolate glaze"]
    },
    {
        "id": 7,
        "name": "Vanilla Cupcakes",
        "price": 80,
        "category": "Desserts",
        "available": True,
        "vegetarian": True,
        "description": "Soft eggless vanilla cupcakes topped with creamy vanilla frosting.",
        "ingredients": [ALL_PURPOSE_FLOUR, "Sugar", "Milk", "Butter", VANILLA_EXTRACT, BAKING_POWDER]
    },

    # ---------------- STARTERS ----------------

    {
        "id": 8,
        "name": "Paneer Tikka",
        "price": 220,
        "category": "Starters",
        "available": True,
        "vegetarian": True,
        "description": "Fresh paneer cubes marinated in spiced yogurt and grilled with capsicum and onions.",
        "ingredients": ["Paneer", "Curd", "Capsicum", "Onion", "Ginger garlic paste", "Indian spices"]
    },
    {
        "id": 9,
        "name": "Veg Spring Rolls",
        "price": 150,
        "category": "Starters",
        "available": True,
        "vegetarian": True,
        "description": "Crispy rolls filled with seasoned vegetables and served with a tangy dipping sauce.",
        "ingredients": ["Cabbage", "Carrot", "Capsicum", "Spring roll sheets", SOY_SAUCE, "Seasonings"]
    },
    {
        "id": 10,
        "name": "French Fries",
        "price": 110,
        "category": "Starters",
        "available": True,
        "vegetarian": True,
        "description": "Golden and crispy potato fries seasoned with salt and spices.",
        "ingredients": ["Potatoes", "Cooking oil", "Salt", "Seasonings"]
    },
    {
        "id": 11,
        "name": "Veg Samosa",
        "price": 80,
        "category": "Starters",
        "available": True,
        "vegetarian": True,
        "description": "Crispy pastry filled with spiced potatoes and green peas.",
        "ingredients": [ALL_PURPOSE_FLOUR, "Potatoes", "Green peas", "Green chillies", "Spices", "Cooking oil"]
    },

    # ---------------- FAST FOOD ----------------

    {
        "id": 12,
        "name": "Margherita Pizza",
        "price": 250,
        "category": FAST_FOOD,
        "available": True,
        "vegetarian": True,
        "description": "A classic pizza topped with tomato sauce, mozzarella cheese and fresh herbs.",
        "ingredients": ["Pizza base", "Tomato sauce", "Mozzarella cheese", "Basil", "Oregano"]
    },
    {
        "id": 13,
        "name": "Veg Burger",
        "price": 140,
        "category": FAST_FOOD,
        "available": True,
        "vegetarian": True,
        "description": "A delicious vegetable patty burger with fresh lettuce, tomato and creamy sauce.",
        "ingredients": ["Burger bun", "Vegetable patty", "Lettuce", "Tomato", "Cheese", "Vegetarian sauce"]
    },
    {
        "id": 14,
        "name": "White Sauce Pasta",
        "price": 220,
        "category": FAST_FOOD,
        "available": True,
        "vegetarian": True,
        "description": "Creamy pasta tossed with vegetables, white sauce and Italian herbs.",
        "ingredients": ["Pasta", "Milk", "Butter", ALL_PURPOSE_FLOUR, "Cheese", "Capsicum", "Sweet corn", "Herbs"]
    },
    {
        "id": 15,
        "name": "Veg Sandwich",
        "price": 120,
        "category": FAST_FOOD,
        "available": True,
        "vegetarian": True,
        "description": "Fresh bread filled with crunchy vegetables, cheese and vegetarian spread.",
        "ingredients": ["Bread", "Cucumber", "Tomato", "Onion", "Cheese", "Vegetarian spread"]
    },

    # ---------------- MAIN COURSE ----------------

    {
        "id": 16,
        "name": "Veg Biryani",
        "price": 200,
        "category": MAIN_COURSE,
        "available": True,
        "vegetarian": True,
        "description": "Fragrant basmati rice cooked with fresh vegetables, herbs and aromatic Indian spices.",
        "ingredients": ["Basmati rice", "Carrot", "Beans", "Potatoes", "Curd", "Mint", "Biryani spices"]
    },
    {
        "id": 17,
        "name": "Paneer Butter Masala",
        "price": 240,
        "category": MAIN_COURSE,
        "available": True,
        "vegetarian": True,
        "description": "Soft paneer cubes cooked in a rich and creamy tomato-based gravy.",
        "ingredients": ["Paneer", "Tomatoes", "Butter", "Cream", "Onion", "Indian spices"]
    },
    {
        "id": 18,
        "name": "Veg Fried Rice",
        "price": 170,
        "category": MAIN_COURSE,
        "available": True,
        "vegetarian": True,
        "description": "Fluffy rice stir-fried with fresh vegetables and mild seasonings.",
        "ingredients": ["Rice", "Carrot", "Beans", "Capsicum", "Spring onion", SOY_SAUCE]
    },
    {
        "id": 19,
        "name": "Veg Hakka Noodles",
        "price": 180,
        "category": MAIN_COURSE,
        "available": True,
        "vegetarian": True,
        "description": "Delicious noodles tossed with crunchy vegetables and Chinese-style sauces.",
        "ingredients": ["Vegetarian noodles", "Cabbage", "Carrot", "Capsicum", SOY_SAUCE, "Garlic"]
    },

    # ---------------- BEVERAGES ----------------

    {
        "id": 20,
        "name": "Fresh Orange Juice",
        "price": 90,
        "category": "Beverages",
        "available": True,
        "vegetarian": True,
        "description": "Freshly prepared orange juice with a refreshing citrus taste.",
        "ingredients": ["Fresh oranges", "Water", "Sugar (optional)"]
    },
    {
        "id": 21,
        "name": "Mango Milkshake",
        "price": 130,
        "category": "Beverages",
        "available": True,
        "vegetarian": True,
        "description": "A creamy and refreshing milkshake made with ripe mangoes and chilled milk.",
        "ingredients": ["Fresh mango", "Milk", "Sugar", "Ice cream (optional)"]
    },
    {
        "id": 22,
        "name": "Fresh Lime Soda",
        "price": 70,
        "category": "Beverages",
        "available": True,
        "vegetarian": True,
        "description": "A refreshing fizzy lime drink with a perfect balance of sweet and tangy flavours.",
        "ingredients": ["Fresh lime", "Soda water", "Sugar", "Salt", "Mint"]
    }
]


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/products", methods=["GET"])
def get_products():
    return jsonify(products), 200


@app.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    for product in products:
        if product["id"] == product_id:
            return jsonify(product), 200

    return jsonify({"error": "Product not found"}), 404


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=False
    )
<<<<<<< HEAD

=======
>>>>>>> d445dc1 (Fix SonarQube duplicate string issues)
