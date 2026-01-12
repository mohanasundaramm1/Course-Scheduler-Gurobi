from sqlalchemy import Column, String, Integer, Float, Boolean, ForeignKey, DateTime, Text, Table, CheckConstraint, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from app.database import Base

# Association Table for Prerequisites (Many-to-Many)
class Prerequisite(Base):
    __tablename__ = 'prerequisites'
    course_id = Column(String(20), ForeignKey('courses.id'), primary_key=True)
    prereq_id = Column(String(20), ForeignKey('courses.id'), primary_key=True)
    
    # Validation to prevent self-dependency
    __table_args__ = (CheckConstraint("course_id != prereq_id", name="check_no_self_prereq"),)

class Program(Base):
    __tablename__ = "programs"
    id = Column(String(20), primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    level = Column(String(10), nullable=False) # 'UG' or 'GR'
    total_credits = Column(Integer, nullable=False)
    concentration_required = Column(Boolean, default=True)
    catalog_year = Column(String(20))
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    students = relationship("Student", back_populates="program")
    program_courses = relationship("ProgramCourse", back_populates="program")

class Course(Base):
    __tablename__ = "courses"
    id = Column(String(20), primary_key=True) # e.g. "CS101"
    code = Column(String(20), nullable=False, unique=True)
    title = Column(String(255), nullable=False)
    credits = Column(Integer, default=3)
    level = Column(String(10), nullable=False) # 'UG' or 'GR'
    department = Column(String(10), nullable=False)
    description = Column(Text)
    units_earned = Column(Integer, default=3)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    offerings = relationship("CourseOffering", back_populates="course")
    
    # Prerequisite relationships
    prerequisites = relationship(
        "Course",
        secondary="prerequisites",
        primaryjoin="Course.id==Prerequisite.course_id",
        secondaryjoin="Course.id==Prerequisite.prereq_id",
        backref="required_for"
    )

class ProgramCourse(Base):
    __tablename__ = "program_courses"
    program_id = Column(String(20), ForeignKey("programs.id"), primary_key=True)
    course_id = Column(String(20), ForeignKey("courses.id"), primary_key=True)
    type = Column(String(20), nullable=False) # 'core', 'elective'
    concentration_id = Column(String(50), nullable=True, primary_key=True) # Part of PK to allow same course in multiple concentrations
    min_in_concentration = Column(Integer, default=0) # For "Pick 4 of 6"
    is_required = Column(Boolean, default=False)

    program = relationship("Program", back_populates="program_courses")
    course = relationship("Course")

class CourseOffering(Base):
    __tablename__ = "course_offerings"
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(String(20), ForeignKey("courses.id"))
    term = Column(String(20), nullable=False)
    sections_count = Column(Integer, default=1)
    capacity = Column(Integer, default=30)
    
    __table_args__ = (UniqueConstraint('course_id', 'term', name='unique_course_term'),)
    
    course = relationship("Course", back_populates="offerings")
    time_slots = relationship("TimeSlot", back_populates="offering")

class TimeSlot(Base):
    __tablename__ = "time_slots"
    id = Column(Integer, primary_key=True, index=True)
    offering_id = Column(Integer, ForeignKey("course_offerings.id"))
    section = Column(Integer, nullable=False)
    day_pattern = Column(String(10)) # MWF, TR
    start_time = Column(String(10))
    end_time = Column(String(10))
    room_code = Column(String(20))
    instructor_name = Column(String(100))
    
    offering = relationship("CourseOffering", back_populates="time_slots")

class Student(Base):
    __tablename__ = "students"
    id = Column(String(50), primary_key=True) # NetID
    name = Column(String(255), nullable=False)
    program_id = Column(String(20), ForeignKey("programs.id"))
    concentration_id = Column(String(50))
    start_term = Column(String(20), nullable=False)
    expected_graduation = Column(String(20))
    email = Column(String(255))
    is_active = Column(Boolean, default=True)
    
    program = relationship("Program", back_populates="students")
    enrollments = relationship("StudentEnrollment", back_populates="student")
    transfers = relationship("StudentTransfer", back_populates="student")
    goals = relationship("StudentGoal", back_populates="student")

class StudentEnrollment(Base):
    __tablename__ = "student_enrollments"
    student_id = Column(String(50), ForeignKey("students.id"), primary_key=True)
    course_id = Column(String(20), ForeignKey("courses.id"), primary_key=True)
    term = Column(String(20), nullable=False, primary_key=True)
    status = Column(String(20), nullable=False) # 'completed', 'in_progress', 'planned'
    grade = Column(String(5))
    
    student = relationship("Student", back_populates="enrollments")
    course = relationship("Course")

class StudentTransfer(Base):
    __tablename__ = "student_transfers"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), ForeignKey("students.id"))
    course_id = Column(String(20), ForeignKey("courses.id"), nullable=True) # Internal equivalent
    source_institution = Column(String(255))
    credits = Column(Integer, nullable=False)
    applied_to = Column(String(50)) # e.g., 'Lower Division', 'Elective'
    
    student = relationship("Student", back_populates="transfers")
    course = relationship("Course")

class StudentGoal(Base):
    __tablename__ = "student_goals"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), ForeignKey("students.id"))
    target_term = Column(String(20), nullable=False)
    goal_mode = Column(String(20), nullable=False)
    max_credits = Column(Integer)
    prefer_online = Column(Boolean, default=False)
    
    student = relationship("Student", back_populates="goals")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    password_hash = Column(String(255))
    role = Column(String(50)) # "advisor", "student"
    is_active = Column(Boolean, default=True)
