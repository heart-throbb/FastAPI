from fastapi import FastAPI, Path, HTTPException, Query
import json
from pydantic import Field, BaseModel, field_validator, computed_field, EmailStr
from fastapi.middleware.cors import CORSMiddleware

# for swagger
from fastapi.openapi.docs import get_swagger_ui_html

app = FastAPI(docs_url=None)


@app.get("/docs", include_in_schema=False)
async def custom_swagger_docs():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="FastAPI Swagger UI",
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5.36.0/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5.36.0/swagger-ui.css",
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,  # allow cookies,
    allow_headers=["*"],  # Authorization allow
    allow_methods=["*"],
)


# helper func1
def load_student():
    with open("student.json", "r") as file:
        return json.load(file)


# hepler func2
def save_student(data):
    with open("student.json", "w") as file:
        json.dump(data, file, indent=4)


@app.get("/")
def greeting():
    return {"Hi i am learning FASTAPI"}


@app.get("/hello")
def hello():
    return {"Hello this is Welcome Page"}


@app.get("/student")
def get_all_students():
    return load_student()


##### Path Param
@app.get("/students/{student_id}")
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


class Student(BaseModel):
    id: str = Field(..., examples=["S001"])
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., gt=0, le=100)
    course: str = Field(..., max_length=50)
    marks: int = Field(..., ge=0, le=100)
    email: EmailStr

    # Custom Rule : Name must contain only letters and spaces
    @field_validator("name")  # name=Baka
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters and spaces")

        return value.title()

    @computed_field
    @property  # used with @computed_field
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        else:
            return "F"


@app.post("/create", status_code=201)
def create_student(student: Student):
    data = load_student()

    if student.id in data:
        raise HTTPException(
            status_code=400, detail=f"Student with Id '{student.id}' already exists"
        )

    data[student.id] = student.model_dump(exclude={"id", "grade"})
    save_student(data)

    return {"message": "Student created Successfully", "student": student}


class StudentUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=50)
    age: int | None = Field(None, gt=0, lt=100)
    course: str | None = Field(None, max_length=50)
    marks: int | None = Field(None, ge=0, le=100)
    email: EmailStr | None = None


@app.put("/update/{student_id}")
def update_student(
    updated_student: StudentUpdate,
    student_id: str = Path(..., description="The Id of the student", examples=["S001"]),
):
    data = load_student()

    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student with Id '{student_id}' not found"
        )

    existing_student = data[student_id]

    update = updated_student.model_dump(exclude_unset=True)

    for key, value in update.items():
        existing_student[key] = value

    student = Student(id=student_id, **existing_student)

    data[student_id] = student.model_dump(exclude=["id", "grade"])
    save_student(data)

    return {"Message": "Student Updated Successfully", "student": student}


@app.delete("/delete/{student_id}")
def delete_student(
    student_id: str = Path(..., description="The Id of the student", examples=["S001"])
):
    data = load_student()

    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student with id '{student_id}' not found"
        )

    del data[student_id]
    save_student(data)

    return {"message": f"Student '{student_id}' deleted successfully"}
