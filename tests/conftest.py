import pytest
from app.repository import InMemoryOrderRepository
from app.service import OrderService


@pytest.fixture
def repository():
    repo = InMemoryOrderRepository()
    repo.add_item(item_id="widget", price=10.0)
    repo.add_item(item_id="gadget", price=20.0)
    return repo


@pytest.fixture
def service(repository):
    return OrderService(repository)
