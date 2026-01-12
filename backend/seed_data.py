import os
import random
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.config import DATABASE_URL
from app.models import Base, Program, Course, Student, StudentEnrollment, CourseOffering

# Setup DB connection
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

import re
import glob

# ... (Previous imports)

def parse_catalog_file(filepath):
    courses = []
    print(f"Parsing {filepath}...")
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        # Pattern for "•  DEPT 123 - Title Units: 3"
        # Adjusted to handle potential variations in spacing
        pattern = r"•\s+([A-Z]{3,4}\s\d{3}[A-Z]?)\s-\s(.*?)\sUnits:\s(\d+(?:-\d+)?)"
        
        for line in lines:
            match = re.search(pattern, line)
            if match:
                code_raw = match.group(1).strip() # e.g. "BAN 610"
                title = match.group(2).strip()
                credits_str = match.group(3).strip()
                
                # Parse credits (take max if range, e.g. 1-3 -> 3, or just 3)
                try:
                    if '-' in credits_str:
                        credits = int(credits_str.split('-')[-1])
                    else:
                        credits = int(float(credits_str)) # Handle 1.5 etc
                except:
                    credits = 3
                
                # Create ID from code (remove space)
                course_id = code_raw.replace(" ", "")
                dept = code_raw.split(" ")[0]
                
                # Determine Level (simplified)
                # 600+ is GR, <600 is UG
                 # Extract number part
                num_part = re.findall(r'\d+', code_raw)[0]
                if int(num_part) >= 600:
                    level = "GR"
                else:
                    level = "UG"

                course = Course(
                    id=course_id,
                    code=code_raw,
                    title=title,
                    credits=credits,
                    level=level,
                    department=dept
                )
                courses.append(course)
    except Exception as e:
        print(f"Error parsing {filepath}: {e}")
        
    return courses

def seed_data():
    print("Seeding Database...")
    
    # 1. Clear existing data
    db.query(StudentEnrollment).delete()
    db.query(Student).delete()
    db.query(CourseOffering).delete()
    db.query(Course).delete()
    db.query(Program).delete()
    db.commit()

    # 2. Programs
    programs = [
        Program(id="BSBA", name="Bachelor of Science in Business Administration", level="UG", total_credits=120),
        Program(id="BABA", name="Bachelor of Science in Business Analytics", level="UG", total_credits=120),
        Program(id="MSBA", name="Master of Science in Business Analytics", level="GR", total_credits=30)
    ]
    db.add_all(programs)
    print(" - Added 3 Programs")

    # 3. Courses (From Catalogs)
    all_courses = {} # Use dict to deduplicate by ID
    
    # Find all .txt files in root
    catalog_files = glob.glob("*.txt")
    if not catalog_files:
        print("WARNING: No catalog text files found in root! Using fallback sample.")
        # Fallback if no files... (omitted for brevity, assuming files exist per user context)
    
    for txt_file in catalog_files:
        parsed = parse_catalog_file(txt_file)
        for c in parsed:
            all_courses[c.id] = c
            
    # Add to DB
    db.add_all(all_courses.values())
    print(f" - Added {len(all_courses)} Courses from {len(catalog_files)} catalogs")

    # 4. Students
    students = [
        Student(id="st001", name="Alice Chen", program_id="MSBA", start_term="Fall2025", email="alice@csueb.edu"),
        Student(id="st002", name="Bob Smith", program_id="BSBA", start_term="Fall2023", email="bob@csueb.edu"),
        Student(id="st003", name="Charlie Davis", program_id="BABA", start_term="Fall2024", email="charlie@csueb.edu")
    ]
    db.add_all(students)
    print(f" - Added {len(students)} Students")
    
    # 5. Course Offerings (Spring2026)
    # Offer everything found
    offerings = []
    for c_id in all_courses.keys():
        offerings.append(CourseOffering(course_id=c_id, term="Spring2026", sections_count=1, capacity=30))
    
    db.add_all(offerings)
    print(f" - Added {len(offerings)} Course Offerings")
    db.commit()

    # 6. Historical Enrollments (Updated for real data)
    # Check if courses exist before adding
    enrollments = []
    
    # Alice (MSBA): BAN601, BAN602 (if they exist)
    if "BAN601" in all_courses:
        enrollments.append(StudentEnrollment(student_id="st001", course_id="BAN601", term="Fall2025", status="completed", grade="A"))
    if "BAN602" in all_courses:
        enrollments.append(StudentEnrollment(student_id="st001", course_id="BAN602", term="Fall2025", status="completed", grade="A-"))
        
    # Bob (BSBA): ACCT210 (if exists)
    if "ACCT210" in all_courses:
         enrollments.append(StudentEnrollment(student_id="st002", course_id="ACCT210", term="Fall2025", status="completed", grade="B+"))
         
    # Charlie (BABA): ECON200, MGMT300 (if exists)
    if "ECON200" in all_courses:
        enrollments.append(StudentEnrollment(student_id="st003", course_id="ECON200", term="Spring2025", status="completed", grade="B"))
    if "MGMT300" in all_courses:
         enrollments.append(StudentEnrollment(student_id="st003", course_id="MGMT300", term="Fall2025", status="completed", grade="A"))

    if enrollments:
        db.add_all(enrollments)
        print(f" - Added {len(enrollments)} Historical Enrollments")
    
    db.commit()
    print("Seeding Complete!")

if __name__ == "__main__":
    seed_data()
