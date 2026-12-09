"""Загрузка ≥ 1000 синтетических записей для тестов производительности."""
import random
from datetime import datetime
from src.db import get_collection, ensure_indexes, close_client

def load_synthetic_data(n: int = 1200):
    ensure_indexes()
    coll = get_collection()

    # очищаем только тестовые данные (можно закомментировать)
    coll.delete_many({"studentId": {"$gte": 1001, "$lte": 2200}})

    docs = []
    for i in range(n):
        student_id = 1001 + (i % 200)          # 200 студентов
        course_id = 500 + (i % 30)             # 30 курсов
        semester = random.choice([4, 5, 6])
        docs.append({
            "studentId": student_id,
            "courseId": course_id,
            "semester": semester,
            "status": random.choice(["active", "cancelled"]),
            "enrolledAt": datetime.utcnow()
        })

    # уникальность уже обеспечивается индексом, поэтому часть вставок упадёт —
    # используем ordered=False
    try:
        result = coll.insert_many(docs, ordered=False)
        print(f"Вставлено документов: {len(result.inserted_ids)}")
    except Exception as e:
        print(f"Часть документов отклонена из-за уникальности (ожидаемо): {e}")

    print(f"Всего документов в коллекции: {coll.count_documents({})}")

if __name__ == "__main__":
    load_synthetic_data()
    close_client()
