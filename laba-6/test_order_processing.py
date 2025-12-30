import pytest
from order_processing import process_checkout, OrderRequest, OrderItem


def test_ok_no_coupon():
    r = process_checkout({"user_id": 1, "items": [{"price": 50, "qty": 2}], "coupon": None, "currency": "USD"})
    assert r["subtotal"] == 100
    assert r["discount"] == 0
    assert r["tax"] == 21
    assert r["total"] == 121


def test_ok_save10():
    r = process_checkout({"user_id": 2, "items": [{"price": 30, "qty": 3}], "coupon": "SAVE10", "currency": "USD"})
    assert r["discount"] == 9


def test_ok_save20():
    r = process_checkout({"user_id": 3, "items": [{"price": 100, "qty": 2}], "coupon": "SAVE20", "currency": "USD"})
    assert r["discount"] == 40


def test_unknown_coupon():
    with pytest.raises(ValueError):
        process_checkout({"user_id": 1, "items": [{"price": 10, "qty": 1}], "coupon": "???", "currency": "USD"})


def test_empty_items():
    with pytest.raises(ValueError):
        process_checkout({"user_id": 1, "items": [], "coupon": None, "currency": "USD"})


def test_negative_price():
    with pytest.raises(ValueError):
        process_checkout({"user_id": 1, "items": [{"price": -10, "qty": 1}], "coupon": None, "currency": "USD"})


def test_order_item_validation():
    item = OrderItem(price=100, quantity=2)
    item.validate()  
    
    with pytest.raises(ValueError):
        OrderItem(price=-1, quantity=2).validate()
    
    with pytest.raises(ValueError):
        OrderItem(price=100, quantity=0).validate()


def test_order_request_from_dict():
    request = {"user_id": 1, "items": [{"price": 10, "qty": 2}], "coupon": "SAVE10", "currency": "EUR"}
    order_request = OrderRequest.from_dict(request)
    
    assert order_request.user_id == 1
    assert len(order_request.items) == 1
    assert order_request.items[0].price == 10
    assert order_request.items[0].quantity == 2
    assert order_request.coupon == "SAVE10"
    assert order_request.currency == "EUR"


def test_default_currency():
    r = process_checkout({"user_id": 1, "items": [{"price": 50, "qty": 1}]})
    assert r["currency"] == "USD"


def test_calculate_subtotal():
    items = [OrderItem(price=10, quantity=2), OrderItem(price=20, quantity=3)]
    from order_processing import calculate_subtotal
    assert calculate_subtotal(items) == 80


def test_calculate_discount():
    from order_processing import calculate_discount
    
    #без купона
    assert calculate_discount(100, None) == 0
    
    assert calculate_discount(100, "SAVE10") == 10
    
    #большой заказ
    assert calculate_discount(300, "SAVE20") == 60
    
    #маленький заказ
    assert calculate_discount(100, "SAVE20") == 5
    
    #большой заказ
    assert calculate_discount(200, "VIP") == 50
    
    #маленький заказ
    assert calculate_discount(50, "VIP") == 10


def test_generate_order_id():
    from order_processing import generate_order_id
    assert generate_order_id(123, 5) == "123-5-X"
