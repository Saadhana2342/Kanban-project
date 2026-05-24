from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.db import init_db
from backend.routes.boards import router as boards_router
from backend.routes.tasks import router as tasks_router
import os
import webbrowser
import threading

app = FastAPI(title="Kanban Board API", version="1.0.0")


# Function to open app in default browser
def open_browser():
    webbrowser.open_new("http://127.0.0.1:8000")


# Startup event
@app.on_event("startup")
def startup():
    init_db()

    # Delay browser opening slightly
    threading.Timer(2, open_browser).start()


# Include routers
app.include_router(boards_router)
app.include_router(tasks_router)


# Frontend path
frontend_path = os.path.join(
    os.path.dirname(__file__),
    "..",
    "frontend"
)


# Static files
app.mount(
    "/static",
    StaticFiles(directory=frontend_path),
    name="static"
)


# Home page
@app.get("/")
def serve_index():
    return FileResponse(
        os.path.join(frontend_path, "index.html")
    )


# Board page
@app.get("/board")
def serve_board():
    return FileResponse(
        os.path.join(frontend_path, "board.html")
    )