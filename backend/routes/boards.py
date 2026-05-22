from fastapi import APIRouter, HTTPException
from backend.db import get_connection
from backend.models import BoardCreate, BoardResponse
from typing import List

router = APIRouter(prefix="/boards", tags=["Boards"])

@router.post("", response_model=BoardResponse, status_code=201)
def create_board(board: BoardCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO boards (name) VALUES (%s) RETURNING *", (board.name,))
    new_board = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return new_board

@router.get("", response_model=List[BoardResponse])
def get_boards():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM boards ORDER BY created_at DESC")
    boards = cur.fetchall()
    cur.close()
    conn.close()
    return boards

@router.delete("/{board_id}", status_code=204)
def delete_board(board_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM boards WHERE id = %s", (board_id,))
    if not cur.fetchone():
        raise HTTPException(status_code=404, detail="Board not found")
    cur.execute("DELETE FROM boards WHERE id = %s", (board_id,))
    conn.commit()
    cur.close()
    conn.close()