from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# --- Shared Base Schemas ---
class ProgramBase(BaseModel):
    id: str
    name: str
    level: str
    total_credits: int
    concentration_required: bool = True
    catalog_year: Optional[str] = None
    description: Optional[str] = None

class Program(ProgramBase):
    class Config:
        from_attributes = True

class CourseBase(BaseModel):
    id: str
    code: str
    title: str
    credits: int
    level: str
    department: str
    description: Optional[str] = None
    units_earned: int = 3

class Course(CourseBase):
    class Config:
        from_attributes = True

class CourseOfferingBase(BaseModel):
    term: str
    sections_count: int
    capacity: int

class CourseOffering(CourseOfferingBase):
    id: int
    course_id: str
    class Config:
        from_attributes = True

class StudentEnrollmentBase(BaseModel):
    course_id: str
    term: str
    status: str
    grade: Optional[str] = None

class StudentEnrollment(StudentEnrollmentBase):
    class Config:
        from_attributes = True

class StudentTransferBase(BaseModel):
    source_institution: str
    credits: int
    applied_to: str
    course_id: Optional[str] = None

class StudentTransfer(StudentTransferBase):
    id: int
    class Config:
        from_attributes = True

class StudentBase(BaseModel):
    id: str
    name: str
    program_id: str
    concentration_id: Optional[str] = None
    start_term: str
    expected_graduation: Optional[str] = None
    email: Optional[str] = None

class Student(StudentBase):
    program: Optional[Program] = None
    enrollments: List[StudentEnrollment] = []
    transfers: List[StudentTransfer] = []
    
    class Config:
        from_attributes = True

# --- Optimization Schemas ---
class ScheduleItem(BaseModel):
    course_id: str
    term: str
    section: int = 1

class OptimizationResult(BaseModel):
    student_id: str
    total_credits: int
    status: str
    recommended_courses: List[ScheduleItem]

class OptimizationRequest(BaseModel):
    max_credits: Optional[int] = 12
    target_term: Optional[str] = "Spring2026"
    include_summer: Optional[bool] = True

# --- Auth Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class User(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    class Config:
        from_attributes = True
