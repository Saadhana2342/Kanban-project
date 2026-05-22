from fastapi import APIRouter, HTTPException
from backend.db import get_connection
from backend.models import TaskCreate, TaskUpdate, TaskMove, TaskResponse
from typing import List, Optional

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM boards WHERE id = %s", (task.board_id,))
    if not cur.fetchone():
        raise HTTPException(status_code=404, detail="Board not found")
    cur.execute(
        "INSERT INTO tasks (title, description, status, board_id) VALUES (%s, %s, %s, %s) RETURNING *",
        (task.title, task.description, task.status, task.board_id)
    )
    new_task = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return new_task

@router.get("", response_model=List[TaskResponse])
def get_tasks(board_id: Optional[int] = None):
    conn = get_connection()
    cur = conn.cursor()
    if board_id:
        cur.execute("SELECT * FROM tasks WHERE board_id = %s ORDER BY created_at DESC", (board_id,))
    else:
        cur.execute("SELECT * FROM tasks ORDER BY created_at DESC")
    tasks = cur.fetchall()
    cur.close()
    conn.close()
    return tasks

@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task: TaskUpdate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
    existing = cur.fetchone()
    if not existing:
        raise HTTPException(status_code=404, detail="Task not found")
    title       = task.title       if task.title       is not None else existing["title"]
    description = task.description if task.description is not None else existing["description"]
    status      = task.status      if task.status      is not None else existing["status"]
    cur.execute(
        "UPDATE tasks SET title=%s, description=%s, status=%s WHERE id=%s RETURNING *",
        (title, description, status, task_id)
    )
    updated = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return updated

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM tasks WHERE id = %s", (task_id,))
    if not cur.fetchone():
        raise HTTPException(status_code=404, detail="Task not found")
    cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.commit()
    cur.close()
    conn.close()

@router.put("/{task_id}/move", response_model=TaskResponse)
def move_task(task_id: int, move: TaskMove):
    valid_statuses = ["todo", "doing", "done"]
    if move.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {valid_statuses}")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM tasks WHERE id = %s", (task_id,))
    if not cur.fetchone():
        raise HTTPException(status_code=404, detail="Task not found")
    cur.execute("UPDATE tasks SET status=%s WHERE id=%s RETURNING *", (move.status, task_id))
    updated = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return updated