
const PRODUCT_API = "http://127.0.0.1:5001/products";

const cakeImages = {
    1: "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600",
    2: "https://images.unsplash.com/photo-1565958011703-44f9829ba187?w=600",
    3: "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600",
    4: "https://images.unsplash.com/photo-1464349095431-e9a21285b5f3?w=600"
};

let cart = [];
let cakes = [];

async function loadCakes() {
    const cakeList = document.getElementById("cake-list");

    try {
        const response = await fetch(PRODUCT_API);

        if (!response.ok) {
            throw new Error("Product API returned an error");
        }

        cakes = await response.json();
        cakeList.innerHTML = "";

        cakes.forEach(cake => {
            const card = document.createElement("article");
            card.className = "cake-card";

            card.innerHTML = `
                <img src="${cakeImages[cake.id] || cakeImages[1]}"
                     alt="${cake.name}">
                <div class="cake-info">
                    <h3>${cake.name}</h3>
                    <span class="category">${cake.category}</span>
                    <p class="price">₹${cake.price}</p>
                    <button class="add-button"
                            onclick="addToCart(${cake.id})">
                        🛒 Add to Cart
                    </button>
                </div>
            `;

            cakeList.appendChild(card);
        });

    } catch (error) {
        cakeList.innerHTML =
            "<p>Unable to load cakes. Please check Product Service.</p>";
        console.error("Product Service Error:", error);
    }
}

function addToCart(cakeId) {
    const cake = cakes.find(item => item.id === cakeId);

    if (!cake) return;

    const existing = cart.find(item => item.id === cakeId);

    if (existing) {
        existing.quantity++;
    } else {
        cart.push({...cake, quantity: 1});
    }

    updateCart();
}

function changeQuantity(cakeId, amount) {
    const item = cart.find(cake => cake.id === cakeId);

    if (!item) return;

    item.quantity += amount;

    if (item.quantity <= 0) {
        cart = cart.filter(cake => cake.id !== cakeId);
    }

    updateCart();
}

function updateCart() {
    const cartItems = document.getElementById("cart-items");
    const totalElement = document.getElementById("total");

    let total = 0;
    let count = 0;

    cartItems.innerHTML = "";

    if (cart.length === 0) {
        cartItems.innerHTML = `
            <div class="empty-cart">
                <span>🛍️</span>
                <p>Your cart is waiting for something sweet!</p>
            </div>
        `;
    }

    cart.forEach(cake => {
        total += cake.price * cake.quantity;
        count += cake.quantity;

        cartItems.innerHTML += `
            <div class="cart-row">
                <div>
                    <p>${cake.name}</p>
                    <small>₹${cake.price} each</small>
                </div>
                <div class="quantity-controls">
                    <button onclick="changeQuantity(${cake.id}, -1)">−</button>
                    <span>${cake.quantity}</span>
                    <button onclick="changeQuantity(${cake.id}, 1)">+</button>
                </div>
            </div>
        `;
    });

    totalElement.textContent = total;
    document.getElementById("cart-count").textContent = count;
    document.getElementById("cart-count-side").textContent =
        `${count} item${count === 1 ? "" : "s"}`;
}

function checkout() {
    if (cart.length === 0) {
        alert("Please add a cake to your cart first!");
        return;
    }

    alert("Checkout will be implemented in our next phase!");
}

loadCakes();
