"""
1- The Problem
A normal dictionary accepts ANYTHING. Nobody checks the data.
"""

bad_student = {"name": "", "age": "Twenty", "marks": 150, "email": "not-an-email"}
print(bad_student)


"""
2- BASEMODEL + TYPE HINTS
we describe a student ONCE. Python checks every student against it.
"""
from pydantic import BaseModel


class SimpleStudent(BaseModel):  # Pydantic Model.
    name: str
    age: int
    marks: int


s = SimpleStudent(name="Baka", age="21", marks=80)
print(s.name, s.age, s.marks)


# s = SimpleStudent(name="Baka", age="21", marks="asd")  #------> Gives Error


"""
3 - FIELD() RULES
gt = greater than               lt = less than
ge = greater or equal           le = less or equal
"""
from pydantic import Field


class RuleStudent(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)  # ... = required
    age: int = Field(..., gt=0, lt=100)  # 1 to 99
    marks: int = Field(..., gt=0, le=100)  # 0 to 100
    course: str = "Python"  # default value -> Python
    phone: str | None = None  # Optional field can be empty


s = RuleStudent(name="Baka", age=21, marks=77)
print(s)

"""
4 - EMAILSTR
checks the text really looks like an email.
"""
from pydantic import EmailStr


class EmailStudent(BaseModel):
    name: str
    email: EmailStr


s = EmailStudent(name="Baka", email="baka@gmail.com")
print(s)

# s = EmailStudent(name="Baka", email="bakaatgmail.com") #-----> Give Error

"""
5 - FINAL STUDENT MODEL

1. field_validator  -> our OWN custom rule.
2. computed_field   -> a value Pydantic calculates for US.
"""
from pydantic import field_validator, computed_field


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


s = Student(
    id="S001",
    name="baka",
    age=21,
    course="Python",
    marks=99,
    email="baka@gmail.com",
)

print(s)

"""
6 MODEL_DUMP()
turn a model back into Python dictionary (so that we can save it later)
"""
data = s.model_dump()
print(data)


import json

"""
7 - CHECK OUR REAL DATA (students.json)
Every student in our file will go through the Student Model
"""
with open("student.json", "r") as file:
    raw = json.load(file)

for student_id, info in raw.items():
    # **info to unpack the dictionary
    s = Student(id=student_id, **info)
    print(s.id, s.name, s.grade, s.email)
    print(s)
