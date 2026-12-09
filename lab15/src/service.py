from datetime import datetime
from typing import Optional, List
from pymongo.errors import DuplicateKeyError
from .db import get_collection, ensure_indexes
from .models import Enrollment

class EnrollmentService:
    def __init__(self):
        ensure_indexes()
        self.coll = get_collection()

    def create(self, student_id: int, course_id: int, semester: int) -> dict:
        doc: Enrollment = {
            "studentId": student_id,
            "courseId": course_id,
            "semester": semester,
            "status": "active",
            "enrolledAt": datetime.utcnow()
        }
        try:
            result = self.coll.insert_one(doc)
            doc["_id"] = result.inserted_id
            return doc
        except DuplicateKeyError:
            raise ValueError(
                f"Студент {student_id} уже зарегистрирован на курс {course_id} в семестре {semester}"
            )

    def get_by_student(self, student_id: int) -> List[dict]:
        return list(self.coll.find({"studentId": student_id}))

    def update_status(self, student_id: int, course_id: int, semester: int, status: str) -> bool:
        result = self.coll.update_one(
            {"studentId": student_id, "courseId": course_id, "semester": semester},
            {"$set": {"status": status, "updatedAt": datetime.utcnow()}}
        )
        return result.modified_count > 0

    def delete(self, student_id: int, course_id: int, semester: int) -> bool:
        result = self.coll.delete_one(
            {"studentId": student_id, "courseId": course_id, "semester": semester}
        )
        return result.deleted_count > 0

    def find_one(self, student_id: int, course_id: int, semester: int) -> Optional[dict]:
        return self.coll.find_one(
            {"studentId": student_id, "courseId": course_id, "semester": semester}
        )
