const PRODUCT_API = "http://127.0.0.1:5001/products";
const CART_API = "http://127.0.0.1:5002/cart";
const ORDER_API = "http://127.0.0.1:5003";


// Product images mapped by product ID.
const productImages = {
    1: "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600",
   // Strawberry Cake
    2: "https://images.unsplash.com/photo-1565958011703-44f9829ba187?w=600",
    3: "https://images.unsplash.com/photo-1586985289688-ca3cf47d3e6e?w=600",
    4: "https://images.unsplash.com/photo-1606890737304-57a1ca8a5b62?w=600",

    5: "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?w=600",
    6: "https://images.unsplash.com/photo-1551024506-0bccd828d307?w=600",
    7: "https://images.unsplash.com/photo-1519869325930-281384150729?w=600",

    8: "https://images.unsplash.com/photo-1599487488170-d11ec9c172f0?w=600",
    9: "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=600",
    10: "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=600",
    11: "https://images.unsplash.com/photo-1601050690117-94f5f6fa8bd7?w=600",

    12: "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=600",
    13: "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
    14: "https://images.unsplash.com/photo-1473093295043-cdd812d0e601?w=600",
    15: "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=600",

   16: "https://images.unsplash.com/photo-1789992252165-28c05878c442?auto=format&fit=crop&w=600&q=80",
    17: "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=600",
    18: "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=600",
    19: "https://images.unsplash.com/photo-1585032226651-759b368d7246?w=600",

    21: "https://images.unsplash.com/photo-1572490122747-3968b75cc699?w=600",
    // Fresh Lime Soda
    22: "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=600"
};
// Frontend state.
let products = [];
let selectedCategory = "All";
let searchText = "";


// Safely format text before displaying HTML.
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}


// Get image based on product ID.
function getProductImage(product) {
    return productImages[product.id] || productImages[1];
}


// Load products from Product Service.
async function loadProducts() {
    const productList = document.getElementById("cake-list");

    try {
        const response = await fetch(PRODUCT_API);

        if (!response.ok) {
            throw new Error("Product API returned an error");
        }

        products = await response.json();

        // Display vegetarian products only.
        products = products.filter(product => product.vegetarian === true);

        renderProducts();

    } catch (error) {
        productList.innerHTML =
            "<p>Unable to load products. Please check Product Service.</p>";

        console.error("Product Service Error:", error);
    }
}


// Display products using category and search filters.
function renderProducts() {
    const productList = document.getElementById("cake-list");
    const countElement = document.getElementById("product-count");

    const filteredProducts = products.filter(product => {

        const matchesCategory =
            selectedCategory === "All" ||
            product.category === selectedCategory;

        const matchesSearch =
            product.name.toLowerCase().includes(searchText) ||
            product.category.toLowerCase().includes(searchText);

        return matchesCategory && matchesSearch;
    });

    productList.innerHTML = "";

    countElement.textContent =
        `Showing ${filteredProducts.length} of ${products.length} vegetarian products`;

    if (filteredProducts.length === 0) {
        productList.innerHTML =
            "<p>No products found. Try another search or category.</p>";
        return;
    }

    filteredProducts.forEach(product => {
        productList.appendChild(createProductCard(product));
    });
}


// Create an individual product card.
function createProductCard(product) {
    const card = document.createElement("article");

    card.className = "cake-card";

    const image = escapeHTML(getProductImage(product));
    const name = escapeHTML(product.name);
    const category = escapeHTML(product.category);

    const description = escapeHTML(
        product.description || "Description coming soon."
    );

    const price = Number(product.price).toFixed(0);

    const ingredients = Array.isArray(product.ingredients)
        ? product.ingredients
        : [];

    card.innerHTML = `
        <img src="${image}" alt="${name}" loading="lazy">

        <div class="cake-info">

            <h3>${name}</h3>

            <span class="category">${category}</span>

            <p class="description">${description}</p>

            <details class="ingredients">
                <summary>View Ingredients</summary>

                <ul>
                    ${ingredients.map(item =>
                        `<li>${escapeHTML(item)}</li>`
                    ).join("")}
                </ul>
            </details>

            <p class="price">₹${price}</p>

            <button class="add-button" type="button">
                🛒 Add to Cart
            </button>

        </div>
    `;

    // Clicking the card opens product details.
    card.addEventListener("click", () => {
        showProductDetails(product.id);
    });

    // Add button communicates with Cart Service.
    card.querySelector(".add-button").addEventListener("click", event => {
        event.stopPropagation();
        addToCart(product.id);
    });

    // Prevent ingredients click from opening product details.
    card.querySelector(".ingredients").addEventListener("click", event => {
        event.stopPropagation();
    });

    return card;
}


// Display selected product and recommendations.
function showProductDetails(productId) {

    const selectedProduct = products.find(
        product => product.id === productId
    );

    if (!selectedProduct) return;

    const detailsSection = document.getElementById("cake-details");
    const selectedDiv = document.getElementById("selected-cake");
    const recommendedDiv = document.getElementById("recommended-cakes");

    const ingredients = Array.isArray(selectedProduct.ingredients)
        ? selectedProduct.ingredients
        : [];

    const name = escapeHTML(selectedProduct.name);
    const category = escapeHTML(selectedProduct.category);

    const description = escapeHTML(
        selectedProduct.description || "Description coming soon."
    );

    selectedDiv.innerHTML = `
        <div class="selected-cake-card">

            <h2>${name}</h2>

            <img
                src="${escapeHTML(getProductImage(selectedProduct))}"
                alt="${name}"
            >

            <p><strong>Category:</strong> ${category}</p>

            <p>
                <strong>Price:</strong>
                ₹${Number(selectedProduct.price).toFixed(0)}
            </p>

            <h3>About This Product</h3>

            <p>${description}</p>

            <h3>Ingredients</h3>

            <ul>
                ${ingredients.map(item =>
                    `<li>${escapeHTML(item)}</li>`
                ).join("")}
            </ul>

            <button id="selected-add-button"
                    class="add-button"
                    type="button">
                🛒 Add to Cart
            </button>

        </div>
    `;

    detailsSection.hidden = false;

    document.getElementById("selected-add-button")
        .addEventListener("click", () => {
            addToCart(selectedProduct.id);
        });


    // Recommend products from the same category first.
    const sameCategory = products.filter(product =>
        product.id !== productId &&
        product.category === selectedProduct.category
    );

    // Then recommend products from other categories.
    const otherCategory = products.filter(product =>
        product.id !== productId &&
        product.category !== selectedProduct.category
    );

    const recommendations = [
        ...sameCategory,
        ...otherCategory
    ].slice(0, 3);

    recommendedDiv.innerHTML = "";

    if (recommendations.length === 0) {
        recommendedDiv.innerHTML =
            "<p>No other products available right now.</p>";
    }

    recommendations.forEach(product => {
        recommendedDiv.appendChild(createProductCard(product));
    });

    detailsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}



// ======================================
// CART SERVICE INTEGRATION
// ======================================


// Load cart from Cart Service.
async function loadCart() {

    try {
        const response = await fetch(CART_API);

        if (!response.ok) {
            throw new Error("Unable to retrieve cart");
        }

        const data = await response.json();

        renderCart(data);

    } catch (error) {
        console.error("Cart Service Error:", error);

        document.getElementById("cart-items").innerHTML =
            "<p>Unable to load cart. Please check Cart Service.</p>";
    }
}


// Add product through Cart Service.
async function addToCart(productId) {

    try {
        const response = await fetch(`${CART_API}/add`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                product_id: productId,
                quantity: 1
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to add product");
        }

        await loadCart();

    } catch (error) {
        console.error("Add to Cart Error:", error);
        alert(error.message);
    }
}


// Change quantity through Cart Service.
async function changeQuantity(productId, amount) {

    try {
        const cartResponse = await fetch(CART_API);

        if (!cartResponse.ok) {
            throw new Error("Unable to retrieve cart");
        }

        const cartData = await cartResponse.json();

        const item = cartData.items.find(
            product => product.id === productId
        );

        if (!item) return;

        const newQuantity = item.quantity + amount;

        let response;

        // Remove product if quantity becomes zero.
        if (newQuantity <= 0) {

            response = await fetch(
                `${CART_API}/remove/${productId}`,
                {
                    method: "DELETE"
                }
            );

        } else {

            // Otherwise update quantity.
            response = await fetch(
                `${CART_API}/update/${productId}`,
                {
                    method: "PUT",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        quantity: newQuantity
                    })
                }
            );
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to update quantity");
        }

        await loadCart();

    } catch (error) {
        console.error("Quantity Update Error:", error);
        alert(error.message);
    }
}


// Display cart received from Cart Service.
function renderCart(data) {

    const cartItems = document.getElementById("cart-items");
    const totalElement = document.getElementById("total");

    const items = data.items || [];

    let count = 0;

    cartItems.innerHTML = "";

    if (items.length === 0) {

        cartItems.innerHTML = `
            <div class="empty-cart">
                <span>🛒</span>
                <p>Your cart is waiting for something delicious!</p>
            </div>
        `;
    }

    items.forEach(product => {

        count += product.quantity;

        const row = document.createElement("div");

        row.className = "cart-row";

        row.innerHTML = `
            <div>
                <p>${escapeHTML(product.name)}</p>
                <small>₹${Number(product.price).toFixed(0)} each</small>
            </div>

            <div class="quantity-controls">

                <button type="button"
                        aria-label="Decrease quantity">
                    −
                </button>

                <span>${product.quantity}</span>

                <button type="button"
                        aria-label="Increase quantity">
                    +
                </button>

            </div>
        `;

        const buttons = row.querySelectorAll("button");

        buttons[0].addEventListener("click", () => {
            changeQuantity(product.id, -1);
        });

        buttons[1].addEventListener("click", () => {
            changeQuantity(product.id, 1);
        });

        cartItems.appendChild(row);
    });

    totalElement.textContent = Number(data.total).toFixed(0);

    document.getElementById("cart-count").textContent = count;

    document.getElementById("cart-count-side").textContent =
        `${count} item${count === 1 ? "" : "s"}`;
}



// ======================================
// CHECKOUT
// ======================================



async function checkout() {

    try {
        // Check whether the cart contains products
        const cartResponse = await fetch(CART_API);

        if (!cartResponse.ok) {
            throw new Error("Unable to retrieve cart");
        }

        const cartData = await cartResponse.json();

        if (!cartData.items || cartData.items.length === 0) {
            alert("Please add a product to your cart first!");
            return;
        }

        // Place order through Order Service
        const orderResponse = await fetch(
            `${ORDER_API}/orders/from-cart`,
            {
                method: "POST"
            }
        );

        const orderData = await orderResponse.json();

        if (!orderResponse.ok) {
            throw new Error(
                orderData.error || "Unable to place your order"
            );
        }

        // Display successful order details
        alert(
            `🎉 Order placed successfully!\n\n` +
            `Order ID: ${orderData.order.order_id}\n` +
            `Total: ₹${orderData.order.total}\n` +
            `Status: ${orderData.order.status}`
        );

        // Refresh cart display
        await loadCart();

    } catch (error) {
        console.error("Checkout Error:", error);
        alert(error.message);
    }
}



// ======================================
// SEARCH AND CATEGORY FILTERS
// ======================================


// Search products.
document.getElementById("product-search")
    .addEventListener("input", event => {

        searchText = event.target.value.trim().toLowerCase();

        renderProducts();
    });


// Category filter buttons.
document.getElementById("category-filters")
    .addEventListener("click", event => {

        const button = event.target.closest(".filter-button");

        if (!button) return;

        selectedCategory = button.dataset.category;

        document.querySelectorAll(".filter-button").forEach(item => {

            item.classList.toggle("active", item === button);

        });

        renderProducts();
    });



// ======================================
// INITIAL PAGE LOADING
// ======================================

loadProducts();
loadCart();
