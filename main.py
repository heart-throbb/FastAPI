from fastapi import FastAPI, Path, HTTPException, Query
import json

app = FastAPI()


@app.get("/")
def greeting():
    return {"Hi i am learning FASTAPI"}


@app.get("/hello")
def hello():
    return {"Hello this is Welcome Page"}


def load_student():
    with open("student.json", "r") as file:
        return json.load(file)


@app.get("/student")
def get_all_students():
    return load_student()


##### Path Param
@app.get("/student/{student_id}")
def get_student(
    student_id: str = Path(..., description="The id of student", examples=["S001"])
):
    data = load_student()
    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student with Id '{student_id}' not found"
        )
    return data[student_id]


#### Query Param
@app.get("/filter")
def filter_student(
    course: str = Query(
        None, description="show only students in this course", examples=["Python"]
    )
):
    data = load_student()
    if course is None:
        return data
    filtered_student = {}
    for student_id, info in data.items():
        if info["course"].lower() == course.lower():
            filtered_student[student_id] = info

    return filtered_student


SORT_FIELDS = ["marks", "age", "name"]
SORT_ORDER = ["asc", "desc"]


@app.get("/sort")
def sort_student(
    sort_by: str = Query(
        None, description="Sort by marks, name, age", examples=["marks"]
    ),
    order: str = Query("asc", description="asc or desc", examples=["asc", "desc"]),
):
    if sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort_by '{sort_by}, Choose from {SORT_FIELDS}",
        )

    if order not in SORT_ORDER:
        raise HTTPException(
            status_code=404, detail=f"Invalid order '{order}. Choose from {SORT_ORDER}"
        )

    data = load_student()

    students = []
    for student_id, info in data.items():
        info["id"] = student_id
        students.append(info)

    reverse = order == "desc"
    sorted_students = sorted(students, key=lambda x: x[sort_by], reverse=reverse)

    return sorted_students


@app.get("/paginate")
def paginate_student(
    page: int = Query(1, ge=1, description="Which page you want (start from 1)"),
    limit: int = Query(2, ge=2, description="How many students on one page (2 to 100)"),
):
    data = load_student()

    students = []
    for student_id, info in data.items():
        info["id"] = student_id
        students.append(info)

    start = (page - 1) * limit
    end = start + limit

    page_students = students[start:end]

    total_students = len(students)

    return {
        "page": page,
        "limit": limit,
        "total_students": total_students,
        "students": page_students,
    }
