import pytest
from app.service import OrderService


def test_item_count_zero_for_nonexistent_order(service):
    assert service.item_count(order_id=999) == 0


def test_item_count_returns_correct_count(service, repository):
    repository.add_order(order_id=1, item_ids=["widget", "gadget", "widget"])
    assert service.item_count(order_id=1) == 3


def test_item_count_single_item(service, repository):
    repository.add_order(order_id=2, item_ids=["widget"])
    assert service.item_count(order_id=2) == 1


def test_calculate_total_exact_discount_at_threshold(service, repository):
    # Exactly 5 items: should trigger 10% bulk discount
    # 5 x widget at 10.0 = 50.0, with 10% off = 45.0
    repository.add_item(item_id="w1", price=10.0)
    repository.add_order(order_id=10, item_ids=["w1", "w1", "w1", "w1", "w1"])
    total = service.calculate_total(order_id=10)
    assert total == 45.0, f"Expected 45.0 (10% discount on 50.0), got {total}"


def test_calculate_total_no_discount_below_threshold(service, repository):
    # 4 items: should NOT trigger bulk discount
    # 4 x widget at 10.0 = 40.0, no discount
    repository.add_order(order_id=11, item_ids=["widget", "widget", "widget", "widget"])
    total = service.calculate_total(order_id=11)
    assert total == 40.0, f"Expected 40.0 (no discount), got {total}"


def test_calculate_total_discount_is_ten_percent_not_more_not_less(service, repository):
    # 5 items at 100.0 each = 500.0 subtotal, 10% off = 450.0
    repository.add_item(item_id="expensive", price=100.0)
    repository.add_order(
        order_id=12,
        item_ids=["expensive", "expensive", "expensive", "expensive", "expensive"]
    )
    total = service.calculate_total(order_id=12)
    assert total == 450.0, f"Expected 450.0 (10% of 500), got {total}"


def test_calculate_total_above_threshold_also_discounted(service, repository):
    # 6 items: should also trigger discount
    # 6 x widget at 10.0 = 60.0, with 10% off = 54.0
    repository.add_order(
        order_id=13,
        item_ids=["widget", "widget", "widget", "widget", "widget", "widget"]
    )
    total = service.calculate_total(order_id=13)
    assert total == 54.0, f"Expected 54.0 (10% discount on 60.0), got {total}"


def test_calculate_total_four_items_not_discounted_exact_value(service, repository):
    # Boundary: 4 items should not be discounted (< 5)
    # 4 x gadget at 20.0 = 80.0
    repository.add_order(order_id=14, item_ids=["gadget", "gadget", "gadget", "gadget"])
    total = service.calculate_total(order_id=14)
    assert total == 80.0, f"Expected 80.0 (no discount), got {total}"


def test_calculate_total_five_items_discounted_mixed(service, repository):
    # 5 items mixed: 3 widgets (10.0) + 2 gadgets (20.0) = 70.0, 10% off = 63.0
    repository.add_order(
        order_id=15,
        item_ids=["widget", "widget", "widget", "gadget", "gadget"]
    )
    total = service.calculate_total(order_id=15)
    assert total == 63.0, f"Expected 63.0 (10% discount on 70.0), got {total}"


def test_discount_multiplier_is_subtraction_not_addition(service, repository):
    # If mutant uses 1 + rate instead of 1 - rate, total would be 55.0 instead of 45.0
    repository.add_item(item_id="unit", price=10.0)
    repository.add_order(
        order_id=16,
        item_ids=["unit", "unit", "unit", "unit", "unit"]
    )
    total = service.calculate_total(order_id=16)
    # With correct implementation: 50.0 * 0.9 = 45.0
    # With 1 + 0.10 mutant: 50.0 * 1.1 = 55.0
    assert total == 45.0
    assert total < 50.0  # discount reduces price
