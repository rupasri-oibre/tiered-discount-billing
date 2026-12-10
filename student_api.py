
from fastapi import FastAPI
from pydantic import BaseModel, Field


app = FastAPI()

# Store calculated student results
students = []


class Subject(BaseModel):
    subject: str
    marks: float = Field(ge=0, le=100)


class Student(BaseModel):
    student_name: str
    roll_number: int
    subjects: list[Subject] = Field(min_length=1)
    max_marks: float = Field(gt=0, le=100)


@app.post("/calculate")
def calculate_result(student: Student):

    total_marks = sum(subject.marks for subject in student.subjects)

    total_max_marks = student.max_marks * len(student.subjects)

    average = total_marks / len(student.subjects)

    percentage = (total_marks / total_max_marks) * 100

    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    else:
        grade = "D"

    result = {
        "student_name": student.student_name,
        "roll_number": student.roll_number,
        "total_marks": total_marks,
        "average": round(average, 2),
        "percentage": round(percentage, 2),
        "grade": grade
    }

    students.append(result)

    return result


# Filter students
@app.get("/students")
def filter_students(
    roll_number: int | None = None,
    grade: str | None = None
):

    filtered_students = students

    if roll_number is not None:
        filtered_students = [
            student for student in filtered_students
            if student["roll_number"] == roll_number
        ]

    if grade is not None:
        filtered_students = [
            student for student in filtered_students
            if student["grade"].lower() == grade.lower()
        ]

    return filtered_students


@app.get("/")
def home():
    return {"message": "Student Grade Calculator API is running"}
