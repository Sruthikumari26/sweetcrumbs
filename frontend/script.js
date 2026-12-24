
const PRODUCT_API = "http://localhost:5001/products";

let cart = [];

async function loadCakes() {
    const cakeList = document.getElementById("cake-list");

    try {
        const response = await fetch(PRODUCT_API);

        if (!response.ok) {
            throw new Error("Unable to load cakes");
        }

        const cakes = await response.json();

        cakeList.innerHTML = "";

        cakes.forEach(cake => {
            cakeList.innerHTML += `
                <div class="cake-card">
                    <h3>${cake.name}</h3>
                    <p>Category: ${cake.category}</p>
                    <p>Price: ₹${cake.price}</p>
                    <button onclick="addToCart(${cake.id})">
                        Add to Cart
                    </button>
                </div>
            `;
        });

    } catch (error) {
        cakeList.innerHTML =
            "<p>Unable to connect to Product Service. Please try again.</p>";
        console.error(error);
    }
}

async function addToCart(cakeId) {
    const response = await fetch(PRODUCT_API);
    const cakes = await response.json();

    const cake = cakes.find(item => item.id === cakeId);

    if (cake) {
        cart.push(cake);
        updateCart();
    }
}

function updateCart() {
    const cartItems = document.getElementById("cart-items");
    const totalElement = document.getElementById("total");

    cartItems.innerHTML = "";

    let total = 0;

    cart.forEach((cake, index) => {
        total += cake.price;

        cartItems.innerHTML += `
            <p>
                ${cake.name} - ₹${cake.price}
                <button onclick="removeFromCart(${index})">Remove</button>
            </p>
        `;
    });

    if (cart.length === 0) {
        cartItems.innerHTML = "Your cart is empty.";
    }

    totalElement.textContent = total;
}

function removeFromCart(index) {
    cart.splice(index, 1);
    updateCart();
}

loadCakes();
