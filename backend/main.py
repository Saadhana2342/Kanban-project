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


# Open browser automatically
def open_browser():
    webbrowser.open("http://127.0.0.1:8000")


# Startup event
@app.on_event("startup")
def startup():
    init_db()

    # Open default browser after server starts
    threading.Timer(1.5, open_browser).start()


# Include API routes
app.include_router(boards_router)
app.include_router(tasks_router)


# Frontend path
frontend_path = os.path.join(
    os.path.dirname(__file__),
    "..",
    "frontend"
)


# Mount static files
app.mount(
    "/static",
    StaticFiles(directory=frontend_path),
    name="static"
)


# Serve index page
@app.get("/")
def serve_index():
    return FileResponse(
        os.path.join(frontend_path, "index.html")
    )


# Serve board page
@app.get("/board")
def serve_board():
    return FileResponse(
        os.path.join(frontend_path, "board.html")
    )