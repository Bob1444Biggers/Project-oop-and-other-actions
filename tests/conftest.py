import pytest

from src.models import Category, Product


@pytest.fixture
def sample_product() -> Product:
    return Product("Тест", "Описание", 1000.0, 10)


@pytest.fixture
def sample_product_data() -> dict:
    return {
        "name": "Новый товар",
        "description": "Описание нового товара",
        "price": 500.0,
        "quantity": 3,
    }


@pytest.fixture
def sample_products() -> list[Product]:
    return [
        Product("Samsung Galaxy S23 Ultra", "256GB, Серый цвет, 200MP камера", 180000.0, 5),
        Product("Iphone 15", "512GB, Gray space", 210000.0, 8),
    ]


@pytest.fixture
def sample_category(sample_products: list[Product]) -> Category:
    Category.category_count = 0
    Category.product_count = 0
    return Category(
        name="Смартфоны",
        description="Описание категории смартфонов",
        products=sample_products,
    )


@pytest.fixture
def empty_category() -> Category:
    Category.category_count = 0
    Category.product_count = 0
    return Category("Пустая", "Без товаров")
