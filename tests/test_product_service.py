
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PRODUCT_SERVICE_PATH = PROJECT_ROOT / "services" / "product-service"

sys.path.insert(0, str(PRODUCT_SERVICE_PATH))

import importlib.util
import sys

spec = importlib.util.spec_from_file_location(
    "product_service_app",
    PRODUCT_SERVICE_PATH / "app.py"
)
product_app = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = product_app
spec.loader.exec_module(product_app)


@pytest.fixture
def client():
    product_app.app.config["TESTING"] = True

    with product_app.app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_get_all_products(client):
    response = client.get("/products")

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 22


def test_all_products_are_vegetarian(client):
    response = client.get("/products")

    products = response.get_json()

    assert all(product["vegetarian"] is True for product in products)


def test_products_have_descriptions_and_ingredients(client):
    response = client.get("/products")

    products = response.get_json()

    for product in products:
        assert product["description"]
        assert isinstance(product["ingredients"], list)
        assert len(product["ingredients"]) > 0


def test_get_existing_product(client):
    response = client.get("/products/1")

    assert response.status_code == 200

    product = response.get_json()

    assert product["id"] == 1
    assert product["name"] == "Chocolate Truffle Cake"


def test_get_nonexistent_product(client):
    response = client.get("/products/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Product not found"}
