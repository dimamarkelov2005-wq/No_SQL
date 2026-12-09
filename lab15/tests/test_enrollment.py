import pytest
from src.service import EnrollmentService
from src.db import get_collection, close_client

@pytest.fixture(scope="module")
def service():
    svc = EnrollmentService()
    coll = get_collection()
    # чистим тестовые записи
    coll.delete_many({"studentId": 9999})
    yield svc
    coll.delete_many({"studentId": 9999})
    close_client()

def test_create_success(service):
    doc = service.create(9999, 501, 5)
    assert doc["status"] == "active"
    assert doc["studentId"] == 9999

def test_duplicate_key(service):
    with pytest.raises(ValueError, match="уже зарегистрирован"):
        service.create(9999, 501, 5)

def test_read_and_update(service):
    docs = service.get_by_student(9999)
    assert len(docs) >= 1
    ok = service.update_status(9999, 501, 5, "cancelled")
    assert ok is True
    doc = service.find_one(9999, 501, 5)
    assert doc["status"] == "cancelled"

def test_delete(service):
    ok = service.delete(9999, 501, 5)
    assert ok is True
    assert service.find_one(9999, 501, 5) is None
