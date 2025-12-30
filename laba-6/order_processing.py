from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

# Константы для магических чисел
DEFAULT_CURRENCY = "USD"
DEFAULT_TAX_RATE = 0.21
ORDER_ID_SUFFIX = "X"

# Константы для скидок
COUPON_SAVE10 = "SAVE10"
COUPON_SAVE20 = "SAVE20"
COUPON_VIP = "VIP"

DISCOUNT_SAVE10_RATE = 0.10
DISCOUNT_SAVE20_RATE_HIGH = 0.20
DISCOUNT_SAVE20_RATE_LOW = 0.05
DISCOUNT_SAVE20_THRESHOLD = 200
DISCOUNT_VIP_DEFAULT = 50
DISCOUNT_VIP_SMALL_ORDER = 10
DISCOUNT_VIP_THRESHOLD = 100


@dataclass
class OrderItem:
    """Класс для представления товара в заказе."""
    price: float
    quantity: int
    
    def validate(self) -> None:
        """Валидация данных товара."""
        if self.price <= 0:
            raise ValueError("price must be positive")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")


@dataclass
class OrderRequest:
    """Класс для представления запроса на оформление заказа."""
    user_id: int
    items: List[OrderItem]
    coupon: Optional[str]
    currency: str
    
    @classmethod
    def from_dict(cls, request: Dict) -> 'OrderRequest':
        """Создает объект запроса из словаря."""
        user_id = request.get("user_id")
        items_data = request.get("items", [])
        coupon = request.get("coupon")
        currency = request.get("currency", DEFAULT_CURRENCY)
        
        return cls(
            user_id=user_id,
            items=[OrderItem(price=item["price"], quantity=item["qty"]) for item in items_data],
            coupon=coupon,
            currency=currency
        )
    
    def validate(self) -> None:
        """Валидация запроса."""
        if self.user_id is None:
            raise ValueError("user_id is required")
        
        if not isinstance(self.items, list):
            raise ValueError("items must be a list")
        
        if len(self.items) == 0:
            raise ValueError("items must not be empty")
        
        for item in self.items:
            item.validate()


def calculate_subtotal(items: List[OrderItem]) -> float:
    """Вычисляет сумму заказа без скидок и налогов."""
    return sum(item.price * item.quantity for item in items)


def calculate_discount(subtotal: float, coupon: Optional[str]) -> float:
    """Вычисляет размер скидки на основе купона."""
    if not coupon:
        return 0.0
    
    coupon = coupon.strip()
    
    discount_strategies = {
        COUPON_SAVE10: lambda s: s * DISCOUNT_SAVE10_RATE,
        COUPON_SAVE20: lambda s: (
            s * DISCOUNT_SAVE20_RATE_HIGH if s >= DISCOUNT_SAVE20_THRESHOLD
            else s * DISCOUNT_SAVE20_RATE_LOW
        ),
        COUPON_VIP: lambda s: (
            DISCOUNT_VIP_DEFAULT if s >= DISCOUNT_VIP_THRESHOLD
            else DISCOUNT_VIP_SMALL_ORDER
        ),
    }
    
    if coupon not in discount_strategies:
        raise ValueError("unknown coupon")
    
    return discount_strategies[coupon](subtotal)


def calculate_tax(amount: float) -> float:
    """Вычисляет налог на указанную сумму."""
    return amount * DEFAULT_TAX_RATE


def generate_order_id(user_id: int, items_count: int) -> str:
    """Генерирует уникальный идентификатор заказа."""
    return f"{user_id}-{items_count}-{ORDER_ID_SUFFIX}"


def process_checkout(request: Dict) -> Dict:
    """Основная функция обработки заказа."""
    #разбор запроса
    order_request = OrderRequest.from_dict(request)
    #валидация
    order_request.validate()
    
    #подсчёт subtotal
    subtotal = calculate_subtotal(order_request.items)
    discount = calculate_discount(subtotal, order_request.coupon)
    
    #расчёт скидки
    total_after_discount = max(0.0, subtotal - discount)
    tax = calculate_tax(total_after_discount)
    total = total_after_discount + tax
    
    #расчёт налога
    order_id = generate_order_id(order_request.user_id, len(order_request.items))
    
    return {
        "order_id": order_id,
        "user_id": order_request.user_id,
        "currency": order_request.currency,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "items_count": len(order_request.items),
    }
