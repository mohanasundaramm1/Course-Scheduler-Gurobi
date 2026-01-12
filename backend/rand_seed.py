from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app import models, auth
import random

# Recreate Tables to start fresh
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

def create_chaos_data():
    print("Seeding CHAOS Data...")
    
    # 1. Base Data (Programs, Courses, Offerings) - Same as Strict
    # ... (Reuse the course definitions from seed_detailed_data.py but put them here for standalone run)
    
    # --- Users ---
    hashed_pw = auth.get_password_hash("admin123")
    advisor = models.User(email="admin@csueb.edu", password_hash=hashed_pw, role="advisor")
    db.add(advisor)

    programs = [
        models.Program(id="BSBA", name="Bachelor of Science in Business Administration", level="UG", total_credits=72),
        models.Program(id="MSBA", name="Master of Science in Business Analytics", level="GR", total_credits=30)
    ]
    db.add_all(programs)
    
    # Courses
    msba_courses = [
        {"id": "BAN601", "credits": 3}, {"id": "BAN602", "credits": 3},
        {"id": "BAN610", "credits": 3}, {"id": "BAN620", "credits": 3},
        {"id": "BAN630", "credits": 3}, {"id": "BAN632", "credits": 3},
        {"id": "MGMT601", "credits": 3}, {"id": "MKTG612", "credits": 3},
        {"id": "BAN693", "credits": 3}, # Capstone
        {"id": "BAN670", "credits": 3}, {"id": "BAN671", "credits": 3},
        {"id": "BAN672", "credits": 3}, {"id": "BAN673", "credits": 3},
        {"id": "BAN674", "credits": 3}, {"id": "BAN675", "credits": 3},
    ]
    
    for c in msba_courses:
        db.add(models.Course(
            id=c["id"], code=c["id"], title=f"Course {c['id']}", level="GR", 
            department="BAN", credits=3
        ))
    db.commit()
    
    # Prerequisites
    prereqs = [
        {"course_id": "BAN610", "prereq_id": "BAN601"},
        {"course_id": "BAN620", "prereq_id": "BAN601"},
        {"course_id": "BAN620", "prereq_id": "BAN602"},
        {"course_id": "BAN630", "prereq_id": "BAN602"},
        {"course_id": "BAN693", "prereq_id": "BAN610"}, # Capstone needs Core
    ]
    db.execute(models.Prerequisite.__table__.insert().values(prereqs))
    
    # Offerings (Generous)
    terms = ["Spring2026", "Summer2026", "Fall2026"]
    for c in msba_courses:
        for t in terms:
            db.add(models.CourseOffering(course_id=c["id"], term=t, capacity=50))
    db.commit()

    # --- CHAOS STUDENTS ---
    # Generate 5 Random Students with broken histories
    
    for i in range(1, 6):
        student_id = f"chaos00{i}"
        
        # Decide how many courses they have done (0 to 8)
        num_done = random.randint(0, 8)
        
        # Pick random courses to be "done"
        # Logic Breaking Scenario: They might have done Advanced ones without Foundation!
        # This is invalid data, but we want to see if the optimizer can recover or validly fail.
        # But let's simulate "Valid" Randomness: They followed rules but stopped randomly.
        
        # To make it truly robust, let's just pick random subset.
        # If they took BAN620 but not BAN601, the system should catch that they still need BAN601 if it's a prereq for *future* classes? 
        # Actually, if they *passed* BAN620, we assume they met prereqs or got waived.
        # The Scheduler cares about *Remaining* courses.
        
        done_courses = random.sample(msba_courses, num_done)
        
        s = models.Student(
            id=student_id, name=f"Chaos Student {i} ({num_done} Done)", program_id="MSBA",
            start_term="Spring2026", expected_graduation="Spring2027"
        )
        db.add(s)
        
        for c in done_courses:
            db.add(models.StudentEnrollment(
                student_id=student_id, course_id=c["id"], term="Fall2025", status="completed", grade="B"
            ))
            
    db.commit()
    print("Chaos Seed Complete. 5 Random Students Created.")

if __name__ == "__main__":
    create_chaos_data()
