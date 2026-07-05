from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from datetime import datetime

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
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "message": "Lỗi: Dữ liệu đầu vào không hợp lệ hoặc sai định dạng quy định!",
            "data": None,
            "error": "ERR-VAL-422: Validation error at Request Body fields constraint layout.",
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": request.url.path
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "statusCode": 500,
            "message": "Lỗi hệ thống nội bộ!",
            "data": None,
            "error": str(exc),
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": request.url.path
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
def get_dashboard_analytics():
    metrics = calculate_team_metrics()
    data_metrics = {
        "total_tasks": metrics[0],
        "completed_tasks": metrics[1],
        "completion_rate_percentage": metrics[2]
    }
    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "Lấy số liệu thống kê hiệu suất nhóm thành công!",
            "data": data_metrics,
            "error": None,
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": "/tasks/analytics/dashboard"
        }
    )

@app.get("/tasks/search")
def search_tasks(keyword: str = "", status: str = ""):
    result = []
    for task in tasks_db:
        is_match = True
        
        if keyword != "":
            title_match = keyword.lower() in task["title"].lower()
            assignee_match = keyword.lower() in task["assignee"].lower()
            if not title_match and not assignee_match:
                is_match = False
                
        if status != "":
            if task["status"] != status:
                is_match = False
                
        if is_match == True:
            result.append(task)
            
    data_search = {
        "total": len(result),
        "tasks": result
    }
    
    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "Tìm kiếm thành công",
            "data": data_search,
            "error": None,
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": "/tasks/search"
        }
    )

@app.get("/tasks")
def get_all_tasks(status: str = None):
    result = []
    if status != None:
        for task in tasks_db:
            if task["status"] == status:
                result.append(task)
    else:
        for task in tasks_db:
            result.append(task)
            
    return JSONResponse(
        status_code=200,
        content={
            "statusCode": 200,
            "message": "Lấy danh sách công việc thành công!",
            "data": result,
            "error": None,
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": "/tasks"
        }
    )

@app.post("/tasks")
def create_task(task_in: TaskCreateSchema):
    for task in tasks_db:
        if task["title"] == task_in.title:
            return JSONResponse(
                status_code=400,
                content={
                    "statusCode": 400,
                    "message": "Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!",
                    "data": None,
                    "error": "ERR-TASK-01: Task conflict: Title field duplicates an existing record.",
                    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "path": "/tasks"
                }
            )
            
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
        "created_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    tasks_db.append(new_task)
    
    return JSONResponse(
        status_code=201,
        content={
            "statusCode": 201,
            "message": "Khởi tạo công việc mới thành công!",
            "data": new_task,
            "error": None,
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": "/tasks"
        }
    )

@app.get("/tasks/{task_id}")
def get_task_detail(task_id: int):
    for task in tasks_db:
        if task["id"] == task_id:
            return JSONResponse(
                status_code=200,
                content={
                    "statusCode": 200,
                    "message": "Lấy chi tiết công việc thành công!",
                    "data": task,
                    "error": None,
                    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "path": f"/tasks/{task_id}"
                }
            )
            
    return JSONResponse(
        status_code=404,
        content={
            "statusCode": 404,
            "message": "Lỗi: Không tìm thấy ID công việc yêu cầu trong hệ thống!",
            "data": None,
            "error": "ERR-TASK-04: Resource missing error.",
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": f"/tasks/{task_id}"
        }
    )

@app.put("/tasks/{task_id}")
def update_task_status(task_id: int, status_in: TaskStatusUpdateSchema):
    for task in tasks_db:
        if task["id"] == task_id:
            if task["status"] == "done":
                return JSONResponse(
                    status_code=400,
                    content={
                        "statusCode": 400,
                        "message": "Lỗi: Trạng thái công việc cập nhật không đúng quy định!",
                        "data": None,
                        "error": "ERR-TASK-04: Cannot update a task that is already done.",
                        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "path": f"/tasks/{task_id}"
                    }
                )
            
            valid_statuses = ["todo", "in_progress", "done"]
            is_valid = False
            for v in valid_statuses:
                if status_in.status == v:
                    is_valid = True
            
            if is_valid == False:
                return JSONResponse(
                    status_code=400,
                    content={
                        "statusCode": 400,
                        "message": "Lỗi: Trạng thái công việc cập nhật không đúng quy định!",
                        "data": None,
                        "error": "ERR-TASK-03: Business logic error: Invalid task status value.",
                        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "path": f"/tasks/{task_id}"
                    }
                )
                
            task["status"] = status_in.status
            
            return JSONResponse(
                status_code=200,
                content={
                    "statusCode": 200,
                    "message": "Cập nhật tiến độ công việc thành công!",
                    "data": task,
                    "error": None,
                    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "path": f"/tasks/{task_id}"
                }
            )
            
    return JSONResponse(
        status_code=404,
        content={
            "statusCode": 404,
            "message": "Lỗi: Không tìm thấy ID công việc yêu cầu trong hệ thống!",
            "data": None,
            "error": "ERR-TASK-04: Resource missing error.",
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": f"/tasks/{task_id}"
        }
    )

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    index_to_delete = -1
    current_index = 0
    for task in tasks_db:
        if task["id"] == task_id:
            index_to_delete = current_index
        current_index = current_index + 1
        
    if index_to_delete != -1:
        tasks_db.pop(index_to_delete)
        from fastapi import Response
        return Response(status_code=204)
        
    return JSONResponse(
        status_code=404,
        content={
            "statusCode": 404,
            "message": "Lỗi: Không tìm thấy ID công việc yêu cầu trong hệ thống!",
            "data": None,
            "error": "ERR-TASK-04: Resource missing error.",
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "path": f"/tasks/{task_id}"
        }
    )