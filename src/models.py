class Product:
    """Класс для представления товара."""

    name: str
    description: str
    __price: float
    quantity: int

    def __init__(self, name: str, description: str, price: float, quantity: int) -> None:
        self.name = name
        self.description = description
        self.__price = price
        self.quantity = quantity

    def __str__(self) -> str:
        """Возвращает строковое представление товара."""
        return f"{self.name}, {self.__price} руб. Остаток: {self.quantity} шт."

    def __add__(self, other: "Product") -> float:
        """Возвращает общую стоимость всех единиц двух товаров на складе."""
        if isinstance(other, Product):
            return (self.__price * self.quantity) + (other.__price * other.quantity)
        raise TypeError("Складывать можно только объекты класса Product")

    @classmethod
    def new_product(cls, product_data: dict, products_list: list["Product"] | None = None) -> "Product":
        """Создает объект Product из словаря с проверкой дубликатов по имени."""
        name = product_data["name"]
        description = product_data["description"]
        price = product_data["price"]
        quantity = product_data["quantity"]

        if products_list:
            for existing_product in products_list:
                if existing_product.name == name:
                    existing_product.quantity += quantity
                    if price > existing_product.price:
                        existing_product.price = price
                    return existing_product

        return cls(name=name, description=description, price=price, quantity=quantity)

    @property
    def price(self) -> float:
        """Геттер для получения цены товара."""
        return self.__price

    @price.setter
    def price(self, new_price: float) -> None:
        """Сеттер для установки новой цены с проверками."""
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return

        if new_price < self.__price:
            confirmation = input(
                "Вы уверены, что хотите понизить цену? Введите 'y' (да) или 'n' (нет): "
            )
            if confirmation.lower() != "y":
                return

        self.__price = new_price


class Category:
    """Класс для представления категории товаров."""

    name: str
    description: str
    __products: list[Product]

    category_count: int = 0
    product_count: int = 0

    def __init__(self, name: str, description: str, products: list[Product] | None = None) -> None:
        self.name = name
        self.description = description
        self.__products = products if products is not None else []

        Category.category_count += 1
        Category.product_count += len(self.__products)

    def __str__(self) -> str:
        """Возвращает строковое представление категории с общим остатком товаров."""
        total_quantity = sum(product.quantity for product in self.__products)
        return f"{self.name}, количество продуктов: {total_quantity} шт."

    def add_product(self, product: Product) -> None:
        """Добавляет товар в приватный список категории и увеличивает счетчик."""
        self.__products.append(product)
        Category.product_count += 1

    @property
    def products(self) -> str:
        """Геттер для вывода списка товаров категории в заданном формате."""
        return "".join(f"{str(product)}\n" for product in self.__products)

    @property
    def products_list(self) -> list[Product]:
        """Геттер для получения списка объектов товаров (для итератора)."""
        return self.__products


class CategoryIterator:
    """Вспомогательный класс для итерации по товарам категории."""

    category: Category
    index: int

    def __init__(self, category: Category) -> None:
        self.category = category
        self.index = 0

    def __iter__(self) -> "CategoryIterator":
        self.index = 0
        return self

    def __next__(self) -> Product:
        products = self.category.products_list
        if self.index < len(products):
            product = products[self.index]
            self.index += 1
            return product
        raise StopIteration
