from datetime import timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from app.config import DEBUG
from app.database import SessionLocal, engine, get_db
from app import models, schemas, auth

app = FastAPI()

# CORS Middleware
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    # Seed Admin User
    db = SessionLocal()
    user = db.query(models.User).filter(models.User.email == "admin@csueb.edu").first()
    if not user:
        hashed_pw = auth.get_password_hash("admin123")
        new_user = models.User(email="admin@csueb.edu", password_hash=hashed_pw, role="advisor")
        db.add(new_user)
        db.commit()
    db.close()

@app.post("/auth/login", response_model= schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/")
def read_root():
    return {"status": "ok", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/programs", response_model=List[schemas.Program])
def read_programs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    programs = db.query(models.Program).offset(skip).limit(limit).all()
    return programs

@app.get("/courses", response_model=List[schemas.Course])
def read_courses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    courses = db.query(models.Course).offset(skip).limit(limit).all()
    return courses

@app.get("/students", response_model=List[schemas.Student])
def read_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    students = db.query(models.Student).offset(skip).limit(limit).all()
    return students

@app.get("/students/{student_id}", response_model=schemas.Student)
def read_student(student_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@app.get("/students/{student_id}/progress")
def read_student_progress(student_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Calculate Progress
    program = db.query(models.Program).filter(models.Program.id == student.program_id).first()
    total_required = program.total_credits if program else 0
    
    # Earned from Enrollment (completed only)
    enrolled_credits = 0
    for enrollment in student.enrollments:
        if enrollment.status == "completed":
            course = db.query(models.Course).filter(models.Course.id == enrollment.course_id).first()
            if course:
                enrolled_credits += course.units_earned
                
    # Earned from Transfers
    transfer_credits = sum([t.credits for t in student.transfers])
    
    total_earned = enrolled_credits + transfer_credits
    progress_percentage = min(100, int((total_earned / total_required * 100))) if total_required > 0 else 0
    
    return {
        "student_id": student.id,
        "program": program.name if program else "Unknown",
        "total_required": total_required,
        "total_earned": total_earned,
        "transfer_credits": transfer_credits,
        "enrolled_credits": enrolled_credits,
        "progress_percentage": progress_percentage,
        "remaining_credits": max(0, total_required - total_earned)
    }

from app.logic import OptimizationEngine

# Define OptimizationRequest directly in this file as per instruction
class OptimizationRequest(BaseModel):
    max_credits: Optional[int] = None
    target_term: Optional[str] = "Spring2026"
    include_summer: Optional[bool] = True
    mode: Optional[str] = "standard"  # standard, balanced, fast

@app.post("/optimize/{student_id}", response_model=schemas.OptimizationResult)
def optimize_student_schedule(
    student_id: str, 
    request: OptimizationRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    optimizer = OptimizationEngine(db) # Renamed engine to optimizer for consistency with instruction
    try:
        return optimizer.optimize_schedule(
            student_id=student_id, 
            target_term=request.target_term,
            max_credits=request.max_credits,
            include_summer=request.include_summer,
            mode=request.mode
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
