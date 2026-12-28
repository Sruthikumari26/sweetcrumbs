
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CART_SERVICE_PATH = PROJECT_ROOT / "services" / "cart-service"
CHOCLATE_TRUFFLE_CAKE = "Chocolate Truffle Cake"

sys.path.insert(0, str(CART_SERVICE_PATH))

import importlib.util
import sys

spec = importlib.util.spec_from_file_location(
    "cart_service_app",
    CART_SERVICE_PATH / "app.py"
)
cart_app = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = cart_app
spec.loader.exec_module(cart_app)


@pytest.fixture
def client():
    cart_app.app.config["TESTING"] = True
    cart_app.cart.clear()

    with cart_app.app.test_client() as test_client:
        yield test_client

    cart_app.cart.clear()


def mock_product(product_id=1, available=True):
    return {
        "id": product_id,
        "name": {CHOCLATE_TRUFFLE_CAKE},
        "price": 650,
        "available": available
    }


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "Cart Service is healthy"


def test_get_empty_cart(client):
    response = client.get("/cart")

    assert response.status_code == 200
    assert response.get_json() == {
        "items": [],
        "total": 0
    }


@patch("cart_service_app.requests.get")
def test_add_product_to_cart(mock_get, client):
    mock_response = Mock()
    mock_response.json.return_value = mock_product()
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    response = client.post(
        "/cart/add",
        json={"product_id": 1, "quantity": 2}
    )

    assert response.status_code == 201
    assert response.get_json()["cart"][0]["quantity"] == 2
    assert mock_get.called


@patch("cart_service_app.requests.get")
def test_add_existing_product_increases_quantity(mock_get, client):
    mock_response = Mock()
    mock_response.json.return_value = mock_product()
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client.post("/cart/add", json={"product_id": 1, "quantity": 2})
    response = client.post("/cart/add", json={"product_id": 1, "quantity": 3})

    assert response.status_code == 201
    assert len(response.get_json()["cart"]) == 1
    assert response.get_json()["cart"][0]["quantity"] == 5


def test_add_without_product_id(client):
    response = client.post("/cart/add", json={})

    assert response.status_code == 400
    assert response.get_json()["error"] == "product_id is required"


@pytest.mark.parametrize("product_id", [0, -1, "1", True])
def test_add_with_invalid_product_id(client, product_id):
    response = client.post(
        "/cart/add",
        json={"product_id": product_id}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid product_id"


@pytest.mark.parametrize("quantity", [0, -1, "2", True])
def test_add_with_invalid_quantity(client, quantity):
    response = client.post(
        "/cart/add",
        json={"product_id": 1, "quantity": quantity}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Quantity must be a positive integer"


@patch("cart_service_app.requests.get")
def test_add_unavailable_product(mock_get, client):
    mock_response = Mock()
    mock_response.json.return_value = mock_product(available=False)
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    response = client.post(
        "/cart/add",
        json={"product_id": 1}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Product is not available"


@patch("cart_service_app.requests.get")
def test_product_not_found(mock_get, client):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError(
        response=Mock(status_code=404)
    )
    mock_get.return_value = mock_response

    response = client.post(
        "/cart/add",
        json={"product_id": 999}
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Product not found"


@patch("cart_service_app.requests.get")
def test_product_service_http_error(mock_get, client):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError(
        response=Mock(status_code=500)
    )
    mock_get.return_value = mock_response

    response = client.post(
        "/cart/add",
        json={"product_id": 1}
    )

    assert response.status_code == 502
    assert response.get_json()["error"] == "Product Service returned an error"


@patch("cart_service_app.requests.get")
def test_product_service_unavailable(mock_get, client):
    mock_get.side_effect = requests.ConnectionError()

    response = client.post(
        "/cart/add",
        json={"product_id": 1}
    )

    assert response.status_code == 503
    assert response.get_json()["error"] == "Product Service is unavailable"


def test_remove_product(client):
    cart_app.cart.append({
        "id": 1,
        "name": {CHOCLATE_TRUFFLE_CAKE},
        "price": 650,
        "quantity": 2
    })

    response = client.delete("/cart/remove/1")

    assert response.status_code == 200
    assert response.get_json()["cart"] == []


def test_clear_cart(client):
    cart_app.cart.append({
        "id": 1,
        "name": {CHOCLATE_TRUFFLE_CAKE},
        "price": 650,
        "quantity": 2
    })

    response = client.delete("/cart/clear")

    assert response.status_code == 200
    assert response.get_json()["message"] == "Cart cleared successfully"
    assert cart_app.cart == []


def test_update_cart_quantity(client):
    cart_app.cart.append({
        "id": 1,
        "name": {CHOCLATE_TRUFFLE_CAKE},
        "price": 650,
        "quantity": 2
    })

    response = client.put(
        "/cart/update/1",
        json={"quantity": 5}
    )

    assert response.status_code == 200
    assert response.get_json()["cart"][0]["quantity"] == 5


def test_update_without_quantity(client):
    response = client.put("/cart/update/1", json={})

    assert response.status_code == 400
    assert response.get_json()["error"] == "quantity is required"


@pytest.mark.parametrize("quantity", [0, -1, "3", True])
def test_update_with_invalid_quantity(client, quantity):
    response = client.put(
        "/cart/update/1",
        json={"quantity": quantity}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Quantity must be a positive integer"


def test_update_missing_product(client):
    response = client.put(
        "/cart/update/999",
        json={"quantity": 3}
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Product not found in cart"


def test_cart_total(client):
    cart_app.cart.extend([
        {
            "id": 1,
            "name": {CHOCLATE_TRUFFLE_CAKE},
            "price": 650,
            "quantity": 2
        },
        {
            "id": 2,
            "name": "Strawberry Cake",
            "price": 750,
            "quantity": 1
        }
    ])

    response = client.get("/cart")

    assert response.status_code == 200
    assert response.get_json()["total"] == 2050

