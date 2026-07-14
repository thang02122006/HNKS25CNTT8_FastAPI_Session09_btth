from datetime import datetime
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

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
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=1)
    assignee: str = Field(..., min_length=1)
    priority: int = Field(..., ge=1, le=5)


class TaskStatusUpdateSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=1)
    assignee: str = Field(..., min_length=1)
    priority: int = Field(..., ge=1, le=5)
    status: Literal["todo", "done"]


@app.get("/tasks")
def get_tasks(status_filter: Optional[str] = Query(None, alias="status")):
    if status_filter:
        data = [task for task in tasks_db if task["status"] == status_filter]
    else:
        data = tasks_db

    return {
        "statusCode": status.HTTP_200_OK,
        "message": "Lấy danh sách công việc thành công!",
        "data": data,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": "/tasks"
    }


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_tasks(tasks_in: TaskCreateSchema):
    for task in tasks_db:
        if task["title"] == tasks_in.title:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "message": "Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!",
                    "data": None,
                    "error": "ERR-TASK-01",
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "path": "/tasks"
                }
            )

    new_task = tasks_in.model_dump()
    new_task["id"] = max(task["id"] for task in tasks_db) + 1 if tasks_db else 1
    new_task["status"] = "todo"
    new_task["created_at"] = datetime.utcnow().isoformat() + "Z"

    tasks_db.append(new_task)

    return {
        "statusCode": status.HTTP_201_CREATED,
        "message": "Khởi tạo công việc mới thành công!",
        "data": new_task,
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": "/tasks"
    }


@app.put("/tasks/{task_id}")
def update_task(task_id: int, status_in: TaskStatusUpdateSchema):
    for task in tasks_db:

        if task["id"] == task_id:

            if task["status"] == "done":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "message": "ERR-TASK-04",
                        "data": task,
                        "error": None,
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "path": f"/tasks/{task_id}"
                    }
                )

            task["title"] = status_in.title
            task["description"] = status_in.description
            task["assignee"] = status_in.assignee
            task["priority"] = status_in.priority
            task["status"] = status_in.status

            return {
                "statusCode": status.HTTP_200_OK,
                "message": "Cập nhật tiến độ công việc thành công!",
                "data": task,
                "error": None,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "path": f"/tasks/{task_id}"
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "message": "ERR-TASK-03",
            "data": None,
            "error": None,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "path": f"/tasks/{task_id}"
        }
    )   

def calculate_team_metrics():
    total_tasks = len(tasks_db)

    completed_tasks = sum(
        1 for task in tasks_db
        if task["status"] == "done"
    )
    if total_tasks == 0:
        completion_rate = 0.0
    else:
        completion_rate = round(completed_tasks / total_tasks * 100, 1)

    return total_tasks, completed_tasks, completion_rate

@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics():

    total_tasks, completed_tasks, completion_rate = calculate_team_metrics()

    return {
        "statusCode": status.HTTP_200_OK,
        "message": "Lấy số liệu thống kê hiệu suất nhóm thành công!",
        "data": {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "completion_rate_percentage": completion_rate
        },
        "error": None,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "path": "/tasks/analytics/dashboard"
    }