import pytest
from app.service import OrderService
from app.repository import InMemoryOrderRepository


def test_item_count_zero_for_missing_order(service):
    count = service.item_count(order_id=999)
    assert count == 0


def test_item_count_correct_for_existing_order(service, repository):
    repository.add_order(order_id=1, item_ids=["widget", "gadget", "widget"])
    assert service.item_count(order_id=1) == 3


def test_item_count_single_item(service, repository):
    repository.add_order(order_id=10, item_ids=["widget"])
    assert service.item_count(order_id=10) == 1


def test_calculate_total_exactly_at_bulk_threshold_gets_discount(service, repository):
    # 5 items at $10 each = $50, with 10% discount = $45
    repository.add_item(item_id="cheap", price=10.0)
    repository.add_order(order_id=50, item_ids=["cheap", "cheap", "cheap", "cheap", "cheap"])
    total = service.calculate_total(order_id=50)
    assert total == 45.0, f"Expected 45.0 but got {total} — 5 items should trigger bulk discount"


def test_calculate_total_one_below_threshold_no_discount(service, repository):
    # 4 items at $10 each = $40, no discount
    repository.add_item(item_id="cheap", price=10.0)
    repository.add_order(order_id=40, item_ids=["cheap", "cheap", "cheap", "cheap"])
    total = service.calculate_total(order_id=40)
    assert total == 40.0, f"Expected 40.0 but got {total} — 4 items should NOT trigger bulk discount"


def test_calculate_total_discount_rate_is_exactly_ten_percent(service, repository):
    # 5 items at $100 each = $500, with 10% discount = $450
    repository.add_item(item_id="pricey", price=100.0)
    repository.add_order(order_id=500, item_ids=["pricey"] * 5)
    total = service.calculate_total(order_id=500)
    assert total == 450.0, f"Expected 450.0 (10% off $500) but got {total}"


def test_calculate_total_above_threshold_gets_discount(service, repository):
    # 6 items at $10 each = $60, with 10% discount = $54
    repository.add_item(item_id="cheap", price=10.0)
    repository.add_order(order_id=60, item_ids=["cheap"] * 6)
    total = service.calculate_total(order_id=60)
    assert total == 54.0, f"Expected 54.0 but got {total} — 6 items should trigger bulk discount"


def test_calculate_total_threshold_boundary_4_vs_5(service, repository):
    """Explicitly test the boundary to catch off-by-one mutations on threshold."""
    repository.add_item(item_id="item", price=10.0)
    
    # 4 items: no discount
    repository.add_order(order_id=4, item_ids=["item"] * 4)
    total_4 = service.calculate_total(order_id=4)
    assert total_4 == 40.0

    # 5 items: discount applies
    repository.add_order(order_id=5, item_ids=["item"] * 5)
    total_5 = service.calculate_total(order_id=5)
    assert total_5 == 45.0

    # The two totals must differ to confirm boundary is at 5
    assert total_4 != total_5


def test_calculate_total_no_discount_three_items(service, repository):
    # 3 items: widget($10) + gadget($20) + widget($10) = $40, no discount
    repository.add_order(order_id=3, item_ids=["widget", "gadget", "widget"])
    total = service.calculate_total(order_id=3)
    assert total == 40.0


def test_discount_multiplier_produces_correct_value(repository):
    """Test that 1 - BULK_DISCOUNT_RATE is applied correctly (not added, not subtracted directly)."""
    repo = InMemoryOrderRepository()
    repo.add_item(item_id="x", price=50.0)
    repo.add_order(order_id=1, item_ids=["x"] * 5)
    svc = OrderService(repo)
    total = svc.calculate_total(order_id=1)
    # 5 * 50 = 250, 10% off = 225
    assert total == 225.0
