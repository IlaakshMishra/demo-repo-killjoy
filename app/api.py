from app.service import OrderService


def handle_get_order(service: OrderService, order_id: int) -> dict:
    order_items = service._repository.get_order(order_id)
    if order_items is None:
        return {"error": "not found"}
    total = service.calculate_total(order_id)
    return {"order_id": order_id, "total": total, "is_bulk_order": len(order_items) >= 5}
