import json
from pathlib import Path

import pytest

from src.models import Category, CategoryIterator, Product
from src.utils import load_data_from_json


def test_product_init() -> None:
    """Проверка корректности инициализации объекта Product."""
    product = Product("Тестовый товар", "Описание товара", 1500.50, 10)
    assert product.name == "Тестовый товар"
    assert product.description == "Описание товара"
    assert product.price == 1500.50
    assert product.quantity == 10


def test_category_init(sample_category: Category) -> None:
    """Проверка корректности инициализации объекта Category и геттера products."""
    assert sample_category.name == "Смартфоны"
    assert sample_category.description == "Описание категории смартфонов"
    expected_str = (
        "Samsung Galaxy S23 Ultra, 180000.0 руб. Остаток: 5 шт.\n"
        "Iphone 15, 210000.0 руб. Остаток: 8 шт.\n"
    )
    assert sample_category.products == expected_str


def test_category_counters(sample_category: Category) -> None:
    """Проверка подсчёта количества категорий и товаров."""
    assert Category.category_count == 1
    assert Category.product_count == 2

    extra_product = Product("Телевизор", "4К экран", 50000.0, 3)
    Category("Телевизоры", "Описание телевизоров", [extra_product])

    assert Category.category_count == 2
    assert Category.product_count == 3


def test_load_data_from_json(tmp_path: Path) -> None:
    """Проверка загрузки категорий и товаров из JSON-файла."""
    Category.category_count = 0
    Category.product_count = 0

    test_data = [
        {
            "name": "Книги",
            "description": "Художественная литература",
            "products": [
                {"name": "1984", "description": "Роман-антиутопия", "price": 500.0, "quantity": 12}
            ],
        }
    ]
    json_file = tmp_path / "test_products.json"
    json_file.write_text(json.dumps(test_data, ensure_ascii=False), encoding="utf-8")

    categories = load_data_from_json(str(json_file))

    assert len(categories) == 1
    assert isinstance(categories[0], Category)
    assert categories[0].name == "Книги"
    assert categories[0].products == "1984, 500.0 руб. Остаток: 12 шт.\n"
    assert Category.category_count == 1
    assert Category.product_count == 1


def test_product_price_setter_invalid(
    sample_product: Product, capsys: pytest.CaptureFixture[str]
) -> None:
    """Проверка запрета установки нулевой или отрицательной цены."""
    sample_product.price = -50
    captured = capsys.readouterr()
    assert "Цена не должна быть нулевая или отрицательная" in captured.out
    assert sample_product.price == 1000.0

    sample_product.price = 0
    captured = capsys.readouterr()
    assert "Цена не должна быть нулевая или отрицательная" in captured.out
    assert sample_product.price == 1000.0


def test_product_price_setter_increase(sample_product: Product) -> None:
    """Проверка повышения цены товара."""
    sample_product.price = 1500.0
    assert sample_product.price == 1500.0


def test_product_price_setter_decrease_confirm(
    sample_product: Product, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Проверка подтверждения понижения цены (ввод 'y')."""
    monkeypatch.setattr("builtins.input", lambda _: "y")
    sample_product.price = 800.0
    assert sample_product.price == 800.0


def test_product_price_setter_decrease_cancel(
    sample_product: Product, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Проверка отмены понижения цены (ввод 'n')."""
    monkeypatch.setattr("builtins.input", lambda _: "n")
    sample_product.price = 800.0
    assert sample_product.price == 1000.0


def test_new_product(sample_product_data: dict) -> None:
    """Проверка создания товара через класс-метод new_product."""
    product = Product.new_product(sample_product_data)
    assert isinstance(product, Product)
    assert product.name == "Новый товар"
    assert product.description == "Описание нового товара"
    assert product.price == 500.0
    assert product.quantity == 3


def test_new_product_duplicate(sample_products: list[Product]) -> None:
    """Проверка объединения дубликатов и выбора максимальной цены в new_product."""
    data = {
        "name": "Samsung Galaxy S23 Ultra",
        "description": "256GB, Серый цвет, 200MP камера",
        "price": 190000.0,
        "quantity": 2,
    }
    updated = Product.new_product(data, sample_products)
    assert updated.quantity == 7
    assert updated.price == 190000.0


def test_category_empty_products(empty_category: Category) -> None:
    """Проверка категории без товаров."""
    assert empty_category.products == ""
    assert Category.category_count == 1
    assert Category.product_count == 0


def test_category_add_product(sample_category: Category) -> None:
    """Проверка добавления нового товара через add_product."""
    new_item = Product("Xiaomi Redmi Note 11", "1024GB, Синий", 31000.0, 14)
    sample_category.add_product(new_item)
    assert Category.product_count == 3
    assert "Xiaomi Redmi Note 11, 31000.0 руб. Остаток: 14 шт.\n" in sample_category.products


def test_product_str() -> None:
    """Проверка строкового представления объекта Product."""
    product = Product("Тестовый продукт", "Описание", 1000.0, 2)
    assert str(product) == "Тестовый продукт, 1000.0 руб. Остаток: 2 шт."


def test_category_str(sample_category: Category, empty_category: Category) -> None:
    """Проверка строкового представления объекта Category."""
    assert str(sample_category) == "Смартфоны, количество продуктов: 13 шт."
    assert str(empty_category) == "Пустая, количество продуктов: 0 шт."


def test_product_add(sample_products: list[Product]) -> None:
    """Проверка сложения двух объектов Product."""
    product1, product2 = sample_products
    assert product1 + product2 == 2580000.0


def test_product_add_invalid_type(sample_product: Product) -> None:
    """Проверка ошибки при сложении Product с объектом другого типа."""
    with pytest.raises(TypeError):
        _ = sample_product + 100


def test_category_iterator(sample_category: Category, sample_products: list[Product]) -> None:
    """Проверка итерации по товарам категории через CategoryIterator."""
    iterator = CategoryIterator(sample_category)
    assert list(iterator) == sample_products
    assert list(iterator) == sample_products
