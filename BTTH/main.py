from fastapi import FastAPI, Depends, HTTPException, status
from database import engine, Base, get_db
from models import StudentModel, DepartmentModel, EnrollmentModel, CourseModel, EnrollmentCreate
from sqlalchemy.orm import Session, joinedload

app = FastAPI()

Base.metadata.create_all(bind = engine)

@app.get("/students/{student_id}")
def get_student_detail(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentModel).options(joinedload(StudentModel.department), joinedload(StudentModel.courses)).filter(StudentModel.id == student_id).first()
    if student is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Sinh viên không tồn tại"
        )
    return {
        "id": student.id,
        "full_name": student.full_name,
        "status": student.status,
        "department": {
            "id": student.department.id,
            "name": student.department.name
        },
        "courses": [
            {
                "id": course.id,
                "name": course.name,
                "status": course.status
            } 
            for course in student.courses
        ]
    }

@app.post("/enrollments", status_code = status.HTTP_201_CREATED)
def create_enrollment(enrollment: EnrollmentCreate, db: Session = Depends(get_db)):
    student = db.query(StudentModel).filter(StudentModel.id == enrollment.student_id).first()
    if student is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Sinh viên không tồn tại"
        )
    if student.status != "ACTIVE":
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Sinh viên không ACTIVE"
        )
    course = db.query(CourseModel).filter(CourseModel.id == enrollment.course_id).first()
    if course is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Khóa học không tồn tại"
        )
    if course.status != "OPEN":
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Khóa học đã CLOSED"
        )
    enrolled = db.query(EnrollmentModel).filter(EnrollmentModel.student_id == enrollment.student_id, EnrollmentModel.course_id == enrollment.course_id).first()
    if enrolled:
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Sinh viên đã đăng ký khóa học này"
        )
    new_enrollment = EnrollmentModel(
        student_id = enrollment.student_id,
        course_id = enrollment.course_id
    )
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    return {
        "message": "Đăng ký khóa học thành công",
        "data": new_enrollment
    }