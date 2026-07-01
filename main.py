from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

class createCourse(BaseModel):
    code: str
    name: str
    duration: int = Field(gt=0)
    fee: float = Field(ge=0)

class updateCourse(BaseModel):
    code: str = None
    name: str = None
    duration: int = Field(default=None, gt=0)
    fee: float = Field(default=None, ge=0)


courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

def filter_courses(keyword=None, min_fee=None, max_fee=None):
    result = []

    if keyword:
        for c in courses:
            if keyword.lower() in c["name"].lower() or keyword.lower() in c["code"].lower():
                result.append(c)
    else:
        for c in courses:
            result.append(c)

    if min_fee is not None:
        temp = []
        for c in result:
            if c["fee"] >= min_fee:
                temp.append(c)
        result = temp

    if max_fee is not None:
        temp = []
        for c in result:
            if c["fee"] <= max_fee:
                temp.append(c)
        result = temp

    return result

@app.get("/courses")
def get_courses(keyword: str = None, min_fee: float = None, max_fee: float = None):
    if not courses:
        raise HTTPException(status_code=404, detail="Không có khóa học nào!")

    filtered = filter_courses(keyword, min_fee, max_fee)

    if not filtered:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học phù hợp!")

    return filtered


@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for course in courses:
        if course_id == course["id"]:
            return course
    raise HTTPException(status_code=404, detail="Course not found!")

@app.post("/courses")
def create_course(course: createCourse):
    if not course.name.strip():
        raise HTTPException(status_code=400, detail="Tên khóa học không được rỗng!")

    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(status_code=400, detail="Code đã tồn tại!")

    max_id = 0
    for cour in courses:
        if max_id < cour["id"]:
            max_id = cour["id"]

    course_id = max_id + 1
    new_course = {
        "id": course_id,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }
    courses.append(new_course)
    return new_course

@app.put("/courses/{course_id}")
def update_course(course_id: int, course: updateCourse):
    for cour in courses:
        if cour["id"] == course_id:
            if course.code is not None:
                for c in courses:
                    if c["code"] == course.code and c["id"] != course_id:
                        raise HTTPException(status_code=400, detail="Code đã tồn tại!")
                cour["code"] = course.code
            if course.name is not None:
                if not course.name.strip():
                    raise HTTPException(status_code=400, detail="Tên khóa học không được rỗng!")
                cour["name"] = course.name
            if course.duration is not None:
                cour["duration"] = course.duration
            if course.fee is not None:
                cour["fee"] = course.fee
            return cour
    raise HTTPException(status_code=404, detail="Course not found!")

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for cour in courses:
        if cour["id"] == course_id:
            courses.remove(cour)
            return {"message": "Course deleted successfully!"}
    raise HTTPException(status_code=404, detail="Course not found!")
