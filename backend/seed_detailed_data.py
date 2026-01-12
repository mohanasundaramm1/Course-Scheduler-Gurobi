from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app import models, auth
import random

# Recreate Tables
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

def seed_data():
    print("Seeding Data with Strict MSBA Curriculum...")
    
    # --- 1. Users ---
    hashed_pw = auth.get_password_hash("admin123")
    advisor = models.User(email="admin@csueb.edu", password_hash=hashed_pw, role="advisor")
    db.add(advisor)
    
    hashed_pw_student = auth.get_password_hash("student123")
    alice_user = models.User(email="alice@csueb.edu", password_hash=hashed_pw_student, role="student")
    db.add(alice_user)

    # --- 2. Programs ---
    programs = [
        models.Program(id="BSBA", name="Bachelor of Science in Business Administration", level="UG", total_credits=72),
        models.Program(id="MSBA", name="Master of Science in Business Analytics", level="GR", total_credits=30) # 30 Credits standard for MS
    ]
    db.add_all(programs)
    db.commit()

    # --- 3. Courses (MSBA Specific Flow) ---
    # Foundation (Must be taken first)
    foundation_courses = [
        {"id": "BAN601", "code": "BAN601", "title": "Technology Fundamentals for Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN602", "code": "BAN602", "title": "Quantitative Fundamentals for Analytics", "level": "GR", "dept": "BAN", "credits": 3},
    ]

    # Core (Requires Foundation)
    core_courses = [
        {"id": "BAN610", "code": "BAN610", "title": "Database Management and Warehousing", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN620", "code": "BAN620", "title": "Data Mining", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN630", "code": "BAN630", "title": "Optimization Methods for Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN632", "code": "BAN632", "title": "Big Data Technology and Applications", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "MGMT601", "code": "MGMT601", "title": "Managing in the Digital Economy", "level": "GR", "dept": "MGMT", "credits": 3},
        {"id": "MKTG612", "code": "MKTG612", "title": "Marketing Analytics", "level": "GR", "dept": "MKTG", "credits": 3},
    ]

    # Capstone (Requires Core)
    capstone = [
        {"id": "BAN693", "code": "BAN693", "title": "Business Analytics Capstone Project", "level": "GR", "dept": "BAN", "credits": 3},
    ]

    # Electives (Requires Foundation + Some Core)
    electives = [
        {"id": "BAN670", "code": "BAN670", "title": "Advanced Data Mining", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN671", "code": "BAN671", "title": "Data Visualization", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN672", "code": "BAN672", "title": "Text Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN673", "code": "BAN673", "title": "Time Series Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN674", "code": "BAN674", "title": "Machine Learning for Business", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN675", "code": "BAN675", "title": "Deep Learning for Business", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN676", "code": "BAN676", "title": "Reinforcement Learning", "level": "GR", "dept": "BAN", "credits": 3},
    ]

    all_courses = foundation_courses + core_courses + capstone + electives

    for c in all_courses:
        db.add(models.Course(
            id=c["id"], code=c["code"], title=c["title"], level=c["level"], 
            department=c["dept"], credits=c["credits"], units_earned=c["credits"]
        ))
    db.commit()

    # --- 4. Prerequisites (The Logic) ---
    prereqs = [
        # Core requires Foundations
        {"course_id": "BAN610", "prereq_id": "BAN601"},
        {"course_id": "BAN620", "prereq_id": "BAN601"},
        {"course_id": "BAN620", "prereq_id": "BAN602"},
        {"course_id": "BAN630", "prereq_id": "BAN602"},
        {"course_id": "BAN632", "prereq_id": "BAN601"},
        
        # Advanced Electives require Core (Broadly requiring Data Mining or Optimization)
        {"course_id": "BAN670", "prereq_id": "BAN620"}, # Advanced DM needs DM
        {"course_id": "BAN675", "prereq_id": "BAN620"}, # Deep Learning needs DM
        
        # Capstone requires everything (simplified to require a few key cores)
        {"course_id": "BAN693", "prereq_id": "BAN610"},
        {"course_id": "BAN693", "prereq_id": "BAN620"},
        {"course_id": "BAN693", "prereq_id": "BAN630"},
    ]

    db.execute(models.Prerequisite.__table__.insert().values(prereqs))
    db.commit()

    # --- 5. Program Course Mappings (CRITICAL: Defines Foundation/Core/Elective) ---
    program_courses = []
    
    # Foundation courses - MUST be taken first
    for c in foundation_courses:
        program_courses.append(models.ProgramCourse(
            program_id="MSBA",
            course_id=c["id"],
            type="foundation",
            is_required=True,
            concentration_id=""  # Empty string instead of None for PK
        ))
    
    # Core courses - Required after foundation
    for c in core_courses:
        program_courses.append(models.ProgramCourse(
            program_id="MSBA",
            course_id=c["id"],
            type="core",
            is_required=True,
            concentration_id=""
        ))
    
    # Capstone - Required at the end
    for c in capstone:
        program_courses.append(models.ProgramCourse(
            program_id="MSBA",
            course_id=c["id"],
            type="core",  # Treat capstone as core
            is_required=True,
            concentration_id=""
        ))
    
    # Electives - Optional, taken after core
    for c in electives:
        program_courses.append(models.ProgramCourse(
            program_id="MSBA",
            course_id=c["id"],
            type="elective",
            is_required=False,
            concentration_id=""
        ))
    
    db.add_all(program_courses)
    db.commit()

    # --- 6. Course Offerings ---
    # Offerings pattern: Foundation every term-ish, Core 2x/year, Electives 1x/year
    terms = ["Spring2026", "Summer2026", "Fall2026", "Spring2027"]
    
    for term in terms:
        for c in all_courses:
            # Randomize slightly but bias towards common offerings
            # Foundation always offered
            if c in foundation_courses:
                db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=2, capacity=40))
                continue
            
            # Core offered 70% of time
            if c in core_courses and random.random() > 0.3:
                db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=1, capacity=35))
                continue
            
            # Electives offered 40% of time
            if c in electives and random.random() > 0.6:
                db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=1, capacity=30))

    db.commit()

    # --- 7. Students ---
    # Alice: Logic Check - New MSBA student who JUST started. Has NO credits.
    # Logic should trigger: MUST take BAN 601/602 first.
    alice = models.Student(
        id="st001", name="Alice Chen (New MSBA)", program_id="MSBA",
        start_term="Spring2026", expected_graduation="Spring2027", email="alice@csueb.edu"
    )
    
    # Bob: Experienced MSBA - Has Foundation, needs Core/Electives.
    bob = models.Student(
        id="st002", name="Bob Lee (Continuing MSBA)", program_id="MSBA",
        start_term="Fall2025", expected_graduation="Spring2027"
    )

    db.add(alice)
    db.add(bob)
    db.commit()

    # Bob's History: Completed Foundation
    db.add(models.StudentEnrollment(student_id="st002", course_id="BAN601", term="Fall2025", status="completed", grade="A"))
    db.add(models.StudentEnrollment(student_id="st002", course_id="BAN602", term="Fall2025", status="completed", grade="A"))
    
    db.commit()
    print("Strict MSBA Seeding Complete!")

if __name__ == "__main__":
    seed_data()
