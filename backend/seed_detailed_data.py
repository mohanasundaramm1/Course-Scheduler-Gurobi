from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app import models, auth
import random

# Recreate Tables
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

def seed_data():
    print("Seeding Data with Official CSUEB MSBA Catalog...")
    
    # --- 1. Users ---
    hashed_pw = auth.get_password_hash("admin123")
    advisor = models.User(email="admin@csueb.edu", password_hash=hashed_pw, role="advisor")
    db.add(advisor)
    
    hashed_pw_student = auth.get_password_hash("student123")
    alice_user = models.User(email="alice@csueb.edu", password_hash=hashed_pw_student, role="student")
    db.add(alice_user)

    # --- 2. Programs ---
    # Official: MSBA is 30 units
    programs = [
        models.Program(id="MSBA", name="Master of Science in Business Analytics", level="GR", total_credits=30)
    ]
    db.add_all(programs)
    db.commit()

    # --- 3. Courses (Catalog Alignment) ---
    
    # A. Foundation (Prerequisites for 'Classified Graduate' status)
    foundation_courses = [
        {"id": "BAN601", "code": "BAN601", "title": "Technology Fundamentals for Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN602", "code": "BAN602", "title": "Quantitative Fundamentals for Analytics", "level": "GR", "dept": "BAN", "credits": 3},
    ]

    # B. Core Courses (18 units - Specific List)
    core_courses = [
        {"id": "BAN610", "code": "BAN610", "title": "Database Management and Applications", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN612", "code": "BAN612", "title": "Data Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN622", "code": "BAN622", "title": "Data Engineering and Business Intelligence", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN630", "code": "BAN630", "title": "Optimization Methods for Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN632", "code": "BAN632", "title": "Big Data Technology and Applications", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN674", "code": "BAN674", "title": "Machine Learning for Business Analytics", "level": "GR", "dept": "BAN", "credits": 3},
    ]

    # C. Capstone (Required - 3 units)
    capstone = [
        {"id": "BAN693", "code": "BAN693", "title": "Business Analytics Capstone Project", "level": "GR", "dept": "BAN", "credits": 3},
    ]

    # D. Electives (Select 9 units)
    electives = [
        {"id": "BAN620", "code": "BAN620", "title": "Data Mining", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN660", "code": "BAN660", "title": "Advanced Topics in Big Data", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN670", "code": "BAN670", "title": "Advanced Topics in Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN671", "code": "BAN671", "title": "Generative AI for Business Applications", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN672", "code": "BAN672", "title": "Business Data Visualization", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN673", "code": "BAN673", "title": "Time Series Analytics", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN675", "code": "BAN675", "title": "Text Analytics and Generative AI", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "BAN676", "code": "BAN676", "title": "Deep Learning for Business Applications", "level": "GR", "dept": "BAN", "credits": 3},
        {"id": "MGMT616", "code": "MGMT616", "title": "People Analytics", "level": "GR", "dept": "MGMT", "credits": 3},
        {"id": "MGMT654", "code": "MGMT654", "title": "Enterprise Planning and Control", "level": "GR", "dept": "MGMT", "credits": 3},
        {"id": "MGMT658", "code": "MGMT658", "title": "Project Management", "level": "GR", "dept": "MGMT", "credits": 3},
        {"id": "MGMT662", "code": "MGMT662", "title": "Operations Analytics", "level": "GR", "dept": "MGMT", "credits": 3},
        {"id": "MKTG612", "code": "MKTG612", "title": "Marketing Analytics", "level": "GR", "dept": "MKTG", "credits": 3},
    ]

    all_courses_list = foundation_courses + core_courses + capstone + electives
    
    for c in all_courses_list:
        db.add(models.Course(
            id=c["id"], code=c["code"], title=c["title"], level=c["level"], 
            department=c["dept"], credits=c["credits"], units_earned=c["credits"]
        ))
    db.commit()

    # --- 4. Prerequisites (Catalog Logic) ---
    prereqs = []
    
    # RULE 1: Foundation (601/602) Prerequisite for ALL Core
    # "Students must satisfactorily complete BAN 601... BAN 602..." implied before Core
    for core in core_courses:
        prereqs.append({"course_id": core["id"], "prereq_id": "BAN601"})
        prereqs.append({"course_id": core["id"], "prereq_id": "BAN602"})
        
    # RULE 2: Specific Core Dependencies (Logical Inference + Common Sense for Data Science)
    # BAN674 (ML) likely needs BAN612 (Analytics) or BAN630 (Optimization)
    prereqs.append({"course_id": "BAN674", "prereq_id": "BAN612"})
    
    # RULE 3: Capstone requires Core completion
    # We enforce a few key cores to represent "Core Completion"
    prereqs.append({"course_id": "BAN693", "prereq_id": "BAN610"})
    prereqs.append({"course_id": "BAN693", "prereq_id": "BAN622"})
    prereqs.append({"course_id": "BAN693", "prereq_id": "BAN674"})

    # RULE 4: Elective Prerequisites
    # Most electives need Foundation + possibly Core
    for elec in electives:
        # Minimum: Foundation
        prereqs.append({"course_id": elec["id"], "prereq_id": "BAN601"})
        prereqs.append({"course_id": elec["id"], "prereq_id": "BAN602"})
        
        # Specifics
        if "Deep Learning" in elec["title"] or "Generative AI" in elec["title"]:
             # Advanced AI needs ML (BAN674)
             prereqs.append({"course_id": elec["id"], "prereq_id": "BAN674"})

    db.execute(models.Prerequisite.__table__.insert().values(prereqs))
    db.commit()

    # --- 5. Program Course Mappings ---
    program_courses = []
    
    for c in foundation_courses:
        program_courses.append(models.ProgramCourse(program_id="MSBA", course_id=c["id"], type="foundation", is_required=True, concentration_id=""))
    
    for c in core_courses:
        program_courses.append(models.ProgramCourse(program_id="MSBA", course_id=c["id"], type="core", is_required=True, concentration_id=""))
        
    for c in capstone:
        program_courses.append(models.ProgramCourse(program_id="MSBA", course_id=c["id"], type="core", is_required=True, concentration_id="")) # Capstone is essentially a required core
        
    for c in electives:
        program_courses.append(models.ProgramCourse(program_id="MSBA", course_id=c["id"], type="elective", is_required=False, concentration_id=""))

    db.add_all(program_courses)
    db.commit()

    # --- 6. Course Offerings ---
    # Smart Offering Schedule
    terms = ["Spring2026", "Summer2026", "Fall2026", "Spring2027", "Summer2027", "Fall2027"]
    
    for term in terms:
        is_summer = "Summer" in term
        
        # Foundation: Always offered (high demand)
        for c in foundation_courses:
            db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=2, capacity=50))

        # Core: Offered in major terms (Spring/Fall). Reduced in Summer.
        for c in core_courses:
            if not is_summer:
                db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=1, capacity=40))
            else:
                # Summer often has specific cores like Database or Analytics
                if c["code"] in ["BAN610", "BAN612"]:
                    db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=1, capacity=40))

        # Capstone: Spring/Fall only usually
        for c in capstone:
            if not is_summer:
                 db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=1, capacity=35))

        # Electives: Rotated
        # In Fall/Spring, offer ~60% of electives. In Summer, offer ~20%.
        for c in electives:
            chance = 0.2 if is_summer else 0.6
            if random.random() < chance:
                db.add(models.CourseOffering(course_id=c["id"], term=term, sections_count=1, capacity=30))

    db.commit()

    # --- 7. Students ---
    # Alice: New Student
    alice = models.Student(
        id="st001", name="Alice Chen (New MSBA)", program_id="MSBA",
        start_term="Spring2026", expected_graduation="Spring2027", email="alice@csueb.edu"
    )
    db.add(alice)
    
    # Bob: Completed Foundation
    bob = models.Student(
        id="st002", name="Bob Lee (Continuing)", program_id="MSBA",
        start_term="Fall2025", expected_graduation="Spring2027"
    )
    db.add(bob)
    db.commit()

    # Bob's History
    db.add(models.StudentEnrollment(student_id="st002", course_id="BAN601", term="Fall2025", status="completed", grade="A"))
    db.add(models.StudentEnrollment(student_id="st002", course_id="BAN602", term="Fall2025", status="completed", grade="A"))
    
    db.commit()
    print("Official Catalog Seeding Complete!")

if __name__ == "__main__":
    seed_data()
