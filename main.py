from fastapi import FastAPI ,HTTPException,Path,Query
import json
from pydantic import BaseModel,field_validator,computed_field,EmailStr,Field
app=FastAPI()   
@app.get('/')
def greet():
    return {"hello and welcome to bhind"}
@app.get('/ko')
def greet():
    return {"aMAnjnn"}

def load_data():
    with open("students.json","r") as file:
        return json.load(file)


def save_data(data):
    with open('students.json','w') as file:
        return json.load(file)


@app.get('/student')
def student():
    return load_data()

@app.get('/student/{student_id}')
def get_id(student_id: str=Path(...,description="the id of student")):
    data=load_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"student with id {student_id} does not exist",
        )
    return data[student_id]
@app.get('/filter')
def filter_student(course: str= Query(None, description= "showsonly student in this course")):
    data=load_data()
    if course is None:
        return data
    filtered={}
    for student_id,info in data.items():
        if info['course'].strip().lower()==course.strip().lower():
            filtered[student_id]=info
    return filtered

Sort_Fields=['age','name','marks']
Sort_Order=['asc','desc']
@app.get('/sort')
def sort_students(sort_by: str=Query(None,description="sort by marks,age,name"), order:  str=Query("asc",description='asc or desc')):
    if sort_by not in Sort_Fields:
        raise HTTPException(
            status_code=404,
            detail=f"invalid sort by {sort_by}, choose from {Sort_Fields}"
        )
    if order not in Sort_Order:
        raise HTTPException(
                    status_code=404,
                    detail=f"invalid ordert by {order}, choose from {Sort_Order}"
                )
    data=load_data()
    students=[]
    for student_id,info in data.items():
        info['id']=student_id
        students.append(info)
    reverse=(order=='desc')
    sorted_students=sorted(students,key=lambda s: s[sort_by],reverse=reverse)  
    return sorted_students 



@app.get('/paginate')
def paginate_student(page: int=Query(1,ge=1,description='which page you want'),
                     limit:int=Query(2,ge=1,description="how many students in one page")):
    data=load_data()
    students=[]
    for student_id,info in data.items():
            info['id']=student_id
            students.append(info)

    start=(page-1)*limit
    end=start+limit
    page_student=students[start:end]
    total_students=len(students)
    return {
        "page":page,
        "limit": limit,
        "total_students":total_students,
        " students": page_student    
      }

class Student(BaseModel):
    id      : str = Field(..., examples=["S001"])
    name    : str = Field(..., min_length=2, max_length=50)
    age     : int = Field(..., gt=0, le=100)
    course  : str = Field(..., max_length=50)
    marks   : int = Field(..., ge=0, le=100)
    email   : EmailStr

    #Custom Rule : Name must contain only letters and spaces
    @field_validator("name")#name=Kabir singh
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters and spaces")
        
        return value.title()

    @computed_field
    @property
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



@app.post('/create',status_code=201)
def create_student(student: Student):
    data=load_data()

    if student.id in data:
        raise HTTPException(
            status_code=400,
            detail=f"student with id  {student.id} already exist"
        )


    data[student.id]=student.model_dump(exclude={'id','grade'})
    save_data(data)
    return {'message':"student created suucessfully ",'student': student }

class StudentUpdate(BaseModel):
    name    : str| None=Field(None,min_length=2,max_length=50)
    age     : int|None=Field(None,gt=0,lt=100)
    course  : str| None=Field(None,max_length=50)
    marks   : int|None=Field(None,ge=0,lt=100)
    emial   : EmailStr | None=None

@app.put('/update/{student_id}')
def update_student(
    student_update: StudentUpdate,
    student_id    : str=Path(...,description="The Id of the student")
):
    data=load_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"student with id {student_id} not in data"
        )
    existing=data[student_id]
    update=student_update.model_dump(exclude_unset=True)
    for  key,value in update.items():
        existing[key]=value

    student=Student(id=student_id,**existing)
    data[student_id]=student.model_dump(exclude=['id','grade'])
    save_data(data)
    return {'meassage':"student updated successfully ",'student':student}


@app.delete('/delete/{student_id}')
def delete_student(
    student_id: str=Path(...,description='the id of student')
):
    data=load_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404,
            detail=f"student with id { student_id} not found"
        )
    del data[student_id]
    save_data(data)
    return {'message': f"student id { student_id} deleted successfully"}
