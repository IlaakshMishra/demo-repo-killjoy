def test_calculate_total_no_discount_below_five_items(service, repository):
    repository.add_order(order_id=1, item_ids=["widget", "widget"])
    assert service.calculate_total(order_id=1) == 20.0


def test_calculate_total_exactly_five_items_gets_bulk_discount(service, repository):
    repository.add_order(order_id=2, item_ids=["widget"] * 5)
    # 5 * 10.0 = 50.0, 10% bulk discount at >= 5 items -> 45.0
    assert service.calculate_total(order_id=2) == 45.0


def test_get_page_second_page_returns_correct_slice(repository):
    items = list(range(10))
    page = repository.get_page(items, page=1, page_size=3)
    assert page == [3, 4, 5]
