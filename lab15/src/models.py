from typing import Optional, TypedDict
from datetime import datetime

class Enrollment(TypedDict, total=False):
    studentId: int
    courseId: int
    semester: int
    status: str          # "active" | "cancelled"
    enrolledAt: datetime
    updatedAt: Optional[datetime]
