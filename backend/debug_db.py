from app.database import SessionLocal, engine
from app import models
from sqlalchemy import inspect
from sqlalchemy.orm import Session

def debug_db():
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print("Tables:", tables)
    
    if "student_transfers" not in tables:
        print("ERROR: student_transfers table missing! Exploring creation...")
        models.Base.metadata.create_all(bind=engine)
        print("Created missing tables.")
    else:
        print("student_transfers exists.")

    db = SessionLocal()
    try:
        # Seed Transfer for chaos001
        student = db.query(models.Student).filter(models.Student.id == "chaos001").first()
        if not student:
            print("chaos001 not found.")
            return

        print(f"Student: {student.name}")
        
        # Check existing transfers
        transfers = db.query(models.StudentTransfer).filter(models.StudentTransfer.student_id == "chaos001").all()
        print(f"Generic Transfers Count: {len(transfers)}")
        
        # Create a specific transfer mapping (External -> BAN601)
        # BAN601 is a Foundation course usually required.
        # If we map it, the solver should NOT recommend BAN601.
        
        existing_mapping = db.query(models.StudentTransfer).filter(
            models.StudentTransfer.student_id == "chaos001",
            models.StudentTransfer.course_id == "BAN601"
        ).first()
        
        if not existing_mapping:
            print("Seeding Transfer: Intro to Stats -> BAN601")
            new_transfer = models.StudentTransfer(
                student_id="chaos001",
                course_id="BAN601", # Internal Equivalent
                source_institution="San Jose State University",
                credits=3,
                applied_to="Foundation"
            )
            db.add(new_transfer)
            db.commit()
            print("Transfer seeded.")
        else:
            print("Transfer already exists.")
            
    finally:
        db.close()

if __name__ == "__main__":
    debug_db()
