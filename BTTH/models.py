from pydantic import BaseModel
from sqlalchemy import Column, ForeignKey, Integer, String
from database import Base
from sqlalchemy.orm import relationship

class DepartmentModel(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key = True)
    name = Column(String(100), nullable = False)
    students = relationship("StudentModel", back_populates = "department")

class StudentModel(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key = True)
    full_name = Column(String(100), nullable = False)
    status = Column(String(20), nullable = False, default = "ACTIVE")
    department_id = Column(Integer, ForeignKey("departments.id"))
    department = relationship("DepartmentModel", back_populates = "students")
    enrollments = relationship("EnrollmentModel", back_populates = "student")
    courses = relationship("CourseModel", secondary = "enrollments", back_populates = "students")

class CourseModel(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key = True)
    name = Column(String(100), nullable = False)
    status = Column(String(20), nullable = False, default = "OPEN")
    enrollments = relationship("EnrollmentModel", back_populates = "course")
    students = relationship("StudentModel", secondary = "enrollments", back_populates = "courses")

class EnrollmentModel(Base):
    __tablename__ = "enrollments"
    id = Column(Integer, primary_key = True)
    student_id = Column(Integer, ForeignKey("students.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    student = relationship("StudentModel", back_populates = "enrollments")
    course = relationship("CourseModel", back_populates = "enrollments")

class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int