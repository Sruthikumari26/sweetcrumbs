
import importlib.util
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ORDER_SERVICE_PATH = PROJECT_ROOT / "services" / "order-service"
APP_FILE = ORDER_SERVICE_PATH / "app.py"

spec = importlib.util.spec_from_file_location(
    "order_service_app",
    APP_FILE
)
import sys

order_app = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = order_app
spec.loader.exec_module(order_app)
spec.loader.exec_module(order_app)


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_database = tmp_path / "test_orders.db"

    monkeypatch.setattr(order_app, "DATABASE", str(test_database))

    order_app.initialize_database()
    order_app.app.config["TESTING"] = True

    with order_app.app.test_client() as test_client:
        yield test_client


def sample_items():
    return [
        {
            "id": 1,
            "name": "Chocolate Truffle Cake",
            "price": 650,
            "quantity": 2
        }
    ]


def create_test_order(client):
    response = client.post(
        "/orders",
        json={"items": sample_items()}
    )

    assert response.status_code == 201

    return response.get_json()["order"]["order_id"]


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "Order Service is healthy"
    assert response.get_json()["database"] == "SQLite"


def test_create_order(client):
    response = client.post(
        "/orders",
        json={"items": sample_items()}
    )

    assert response.status_code == 201

    order = response.get_json()["order"]

    assert order["total"] == 1300
    assert order["status"] == "Order Placed"
    assert len(order["items"]) == 1


def test_create_order_with_product_id(client):
    items = [{
        "product_id": 2,
        "name": "Strawberry Cake",
        "price": 750,
        "quantity": 1
    }]

    response = client.post(
        "/orders",
        json={"items": items}
    )

    assert response.status_code == 201
    assert response.get_json()["order"]["items"][0]["id"] == 2


def test_create_order_without_items(client):
    response = client.post("/orders", json={})

    assert response.status_code == 400
    assert response.get_json()["error"] == "Order items are required"


@pytest.mark.parametrize(
    "items",
    [
        [],
        "invalid",
        None,
        [{"name": "Cake"}],
        [{"name": "Cake", "price": -10, "quantity": 1}],
        [{"name": "Cake", "price": 100, "quantity": 0}],
        [{"name": "Cake", "price": True, "quantity": 1}],
        [{"name": "Cake", "price": 100, "quantity": True}],
        ["invalid item"]
    ]
)
def test_create_order_with_invalid_items(client, items):
    response = client.post(
        "/orders",
        json={"items": items}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid order items"


def test_get_all_orders(client):
    create_test_order(client)

    response = client.get("/orders")

    assert response.status_code == 200
    assert len(response.get_json()["orders"]) == 1


def test_get_existing_order(client):
    order_id = create_test_order(client)

    response = client.get(f"/orders/{order_id}")

    assert response.status_code == 200
    assert response.get_json()["order"]["order_id"] == order_id


def test_get_nonexistent_order(client):
    response = client.get("/orders/invalid123")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Order not found"


@pytest.mark.parametrize(
    "status",
    [
        "Order Placed",
        "Confirmed",
        "Preparing",
        "Delivered"
    ]
)
def test_update_order_status(client, status):
    order_id = create_test_order(client)

    response = client.put(
        f"/orders/{order_id}/status",
        json={"status": status}
    )

    assert response.status_code == 200
    assert response.get_json()["order"]["status"] == status


def test_update_status_without_status(client):
    order_id = create_test_order(client)

    response = client.put(
        f"/orders/{order_id}/status",
        json={}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Order status is required"


def test_update_with_invalid_status(client):
    order_id = create_test_order(client)

    response = client.put(
        f"/orders/{order_id}/status",
        json={"status": "Cancelled"}
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid order status"


def test_update_nonexistent_order_status(client):
    response = client.put(
        "/orders/invalid123/status",
        json={"status": "Confirmed"}
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Order not found"


@patch("order_service_app.requests.get")
@patch("order_service_app.requests.delete")
def test_create_order_from_cart(mock_delete, mock_get, client):
    get_response = Mock()
    get_response.json.return_value = {
        "items": sample_items()
    }
    get_response.raise_for_status.return_value = None
    mock_get.return_value = get_response

    delete_response = Mock()
    delete_response.raise_for_status.return_value = None
    mock_delete.return_value = delete_response

    response = client.post("/orders/from-cart")

    assert response.status_code == 201
    assert response.get_json()["message"] == "Order placed successfully"
    assert response.get_json()["order"]["total"] == 1300
    mock_get.assert_called_once()
    mock_delete.assert_called_once()


@patch("order_service_app.requests.get")
def test_cart_service_unavailable(mock_get, client):
    mock_get.side_effect = requests.ConnectionError()

    response = client.post("/orders/from-cart")

    assert response.status_code == 503
    assert response.get_json()["error"] == "Unable to connect to Cart Service"


@patch("order_service_app.requests.get")
def test_cart_service_http_error(mock_get, client):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError()
    mock_get.return_value = mock_response

    response = client.post("/orders/from-cart")

    assert response.status_code == 503


@patch("order_service_app.requests.get")
def test_create_order_from_empty_cart(mock_get, client):
    mock_response = Mock()
    mock_response.json.return_value = {"items": []}
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    response = client.post("/orders/from-cart")

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Your cart is empty or contains invalid items"
    )


@patch("order_service_app.requests.get")
@patch("order_service_app.requests.delete")
def test_order_saved_but_cart_not_cleared(
    mock_delete,
    mock_get,
    client
):
    get_response = Mock()
    get_response.json.return_value = {
        "items": sample_items()
    }
    get_response.raise_for_status.return_value = None
    mock_get.return_value = get_response

    delete_response = Mock()
    delete_response.raise_for_status.side_effect = requests.HTTPError()
    mock_delete.return_value = delete_response

    response = client.post("/orders/from-cart")

    assert response.status_code == 503
    assert response.get_json()["message"] == (
        "Order saved, but cart could not be cleared"
    )
    assert "order" in response.get_json()


@patch("order_service_app.save_order")
def test_create_order_database_failure(mock_save, client):
    mock_save.side_effect = Exception("Database error")

    response = client.post(
        "/orders",
        json={"items": sample_items()}
    )

    assert response.status_code == 500
    assert response.get_json()["error"] == "Unable to save order"


@patch("order_service_app.save_order")
@patch("order_service_app.requests.get")
def test_cart_order_database_failure(mock_get, mock_save, client):
    mock_response = Mock()
    mock_response.json.return_value = {
        "items": sample_items()
    }
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    mock_save.side_effect = Exception("Database error")

    response = client.post("/orders/from-cart")

    assert response.status_code == 500
    assert response.get_json()["error"] == "Unable to save order"
