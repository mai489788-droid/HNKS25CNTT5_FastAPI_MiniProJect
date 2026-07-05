from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
import datetime

app = FastAPI()

tasks_db = [
    {
        "id": 1, 
        "title": "Thiet ke database Shop AI", 
        "description": "Xay dung bang va toi uu index", 
        "assignee": "QuyDev", 
        "priority": 1, 
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2, 
        "title": "Code bo API Authen", 
        "description": "Trien khai filter verify JWT token", 
        "assignee": "FixerQ", 
        "priority": 2, 
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]

class TaskCreateSchema(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=1)
    assignee: str = Field(min_length=1)
    priority: int = Field(ge=1, le=5)

class TaskStatusUpdateSchema(BaseModel):
    status: str

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "message": "Lỗi: Dữ liệu đầu vào không hợp lệ hoặc sai định dạng quy định!",
            "data": None,
            "error": "ERR-VAL-422: Validation error at Request Body fields constraint layout.",
            "timestamp": now,
            "path": str(request.url.path)
        }
    )

@app.exception_handler(Exception)
async def global_error_handler(request: Request, exc: Exception):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    return JSONResponse(
        status_code=500,
        content={
            "statusCode": 500,
            "message": "Lỗi hệ thống nội bộ!",
            "data": None,
            "error": str(exc),
            "timestamp": now,
            "path": str(request.url.path)
        }
    )

def calculate_team_metrics():
    total = 0
    done = 0
    for task in tasks_db:
        total = total + 1
        if task["status"] == "done":
            done = done + 1
            
    rate = 0.0
    if total > 0:
        rate = (done / total) * 100.0
        
    return (total, done, rate)

@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics(response: Response):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    metrics = calculate_team_metrics()
    result = {
        "total_tasks": metrics[0],
        "completed_tasks": metrics[1],
        "completion_rate_percentage": metrics[2]
    }
    
    response.status_code = 200
    return {
        "statusCode": 200,
        "message": "Lấy số liệu thống kê hiệu suất nhóm thành công!",
        "data": result,
        "error": None,
        "timestamp": now,
        "path": "/tasks/analytics/dashboard"
    }

@app.get("/tasks/search")
def search_tasks(response: Response, keyword: str = "", status: str = ""):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    search_result = []
    
    for task in tasks_db:
        match = True
        
        if keyword != "":
            if keyword.lower() not in task["title"].lower() and keyword.lower() not in task["assignee"].lower():
                match = False
                
        if status != "":
            if task["status"] != status:
                match = False
                
        if match == True:
            search_result.append(task)
            
    response.status_code = 200
    return {
        "statusCode": 200,
        "message": "Tìm kiếm thành công",
        "data": {
            "total": len(search_result),
            "tasks": search_result
        },
        "error": None,
        "timestamp": now,
        "path": "/tasks/search"
    }

@app.get("/tasks")
def get_all_tasks(response: Response, status: str = None):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    list_tasks = []
    
    if status != None:
        for task in tasks_db:
            if task["status"] == status:
                list_tasks.append(task)
    else:
        for task in tasks_db:
            list_tasks.append(task)
            
    response.status_code = 200
    return {
        "statusCode": 200,
        "message": "Lấy danh sách công việc thành công!",
        "data": list_tasks,
        "error": None,
        "timestamp": now,
        "path": "/tasks"
    }

@app.post("/tasks")
def create_task(response: Response, task_in: TaskCreateSchema):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    
    for task in tasks_db:
        if task["title"] == task_in.title:
            response.status_code = 400
            return {
                "statusCode": 400,
                "message": "Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!",
                "data": None,
                "error": "ERR-TASK-01: Task conflict: Title field duplicates an existing record.",
                "timestamp": now,
                "path": "/tasks"
            }
            
    max_id = 0
    for task in tasks_db:
        if task["id"] > max_id:
            max_id = task["id"]
            
    new_task = {
        "id": max_id + 1,
        "title": task_in.title,
        "description": task_in.description,
        "assignee": task_in.assignee,
        "priority": task_in.priority,
        "status": "todo",
        "created_at": now
    }
    tasks_db.append(new_task)
    
    response.status_code = 201
    return {
        "statusCode": 201,
        "message": "Khởi tạo công việc mới thành công!",
        "data": new_task,
        "error": None,
        "timestamp": now,
        "path": "/tasks"
    }

@app.get("/tasks/{task_id}")
def get_task_detail(response: Response, task_id: int):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    
    for task in tasks_db:
        if task["id"] == task_id:
            response.status_code = 200
            return {
                "statusCode": 200,
                "message": "Lấy chi tiết công việc thành công!",
                "data": task,
                "error": None,
                "timestamp": now,
                "path": "/tasks/" + str(task_id)
            }
            
    response.status_code = 404
    return {
        "statusCode": 404,
        "message": "Lỗi: Không tìm thấy ID công việc yêu cầu trong hệ thống!",
        "data": None,
        "error": "ERR-TASK-04: Resource missing error.",
        "timestamp": now,
        "path": "/tasks/" + str(task_id)
    }

@app.put("/tasks/{task_id}")
def update_task_status(response: Response, task_id: int, status_in: TaskStatusUpdateSchema):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    
    for task in tasks_db:
        if task["id"] == task_id:
            if task["status"] == "done":
                response.status_code = 400
                return {
                    "statusCode": 400,
                    "message": "Lỗi: Trạng thái công việc cập nhật không đúng quy định!",
                    "data": None,
                    "error": "ERR-TASK-04: Cannot update a task that is already done.",
                    "timestamp": now,
                    "path": "/tasks/" + str(task_id)
                }
            
            valid_status = False
            if status_in.status == "todo" or status_in.status == "in_progress" or status_in.status == "done":
                valid_status = True
                
            if valid_status == False:
                response.status_code = 400
                return {
                    "statusCode": 400,
                    "message": "Lỗi: Trạng thái công việc cập nhật không đúng quy định!",
                    "data": None,
                    "error": "ERR-TASK-03: Business logic error: Invalid task status value.",
                    "timestamp": now,
                    "path": "/tasks/" + str(task_id)
                }
                
            task["status"] = status_in.status
            response.status_code = 200
            return {
                "statusCode": 200,
                "message": "Cập nhật tiến độ công việc thành công!",
                "data": task,
                "error": None,
                "timestamp": now,
                "path": "/tasks/" + str(task_id)
            }
            
    response.status_code = 404
    return {
        "statusCode": 404,
        "message": "Lỗi: Không tìm thấy ID công việc yêu cầu trong hệ thống!",
        "data": None,
        "error": "ERR-TASK-04: Resource missing error.",
        "timestamp": now,
        "path": "/tasks/" + str(task_id)
    }

@app.delete("/tasks/{task_id}")
def delete_task(response: Response, task_id: int):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    found_index = -1
    i = 0
    
    for task in tasks_db:
        if task["id"] == task_id:
            found_index = i
        i = i + 1
        
    if found_index != -1:
        tasks_db.pop(found_index)
        response.status_code = 204
        return None
        
    response.status_code = 404
    return {
        "statusCode": 404,
        "message": "Lỗi: Không tìm thấy ID công việc yêu cầu trong hệ thống!",
        "data": None,
        "error": "ERR-TASK-04: Resource missing error.",
        "timestamp": now,
        "path": "/tasks/" + str(task_id)
    }