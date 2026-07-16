from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models, schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency lấy session DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/enrollments", response_model=schemas.EnrollmentResponse, status_code=201)
def create_enrollment(enrollment: schemas.EnrollmentCreate, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == enrollment.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if student.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Student is inactive")

    course = db.query(models.Course).filter(models.Course.id == enrollment.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.status != "OPEN":
        raise HTTPException(status_code=400, detail="Course is closed")

    existing = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == enrollment.student_id,
        models.Enrollment.course_id == enrollment.course_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled")

    count = db.query(models.Enrollment).filter(models.Enrollment.course_id == enrollment.course_id).count()
    if count >= course.max_students:
        raise HTTPException(status_code=400, detail="Course is full")

    new_enrollment = models.Enrollment(student_id=enrollment.student_id, course_id=enrollment.course_id)
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    return new_enrollment

@app.get("/students/{student_id}/courses", response_model=schemas.StudentCoursesResponse)
def get_student_courses(student_id: int, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    courses = [
        schemas.CourseResponse(id=en.course.id, name=en.course.name)
        for en in student.enrollments
    ]
    return schemas.StudentCoursesResponse(
        student_id=student.id,
        full_name=student.full_name,
        courses=courses
    )
