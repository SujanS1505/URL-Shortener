from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.core.database import init_db
from app.middleware.logger import RequestLoggerMiddleware
from app.routers.shorturls import router as short_router
import os

def create_app():
    app = FastAPI(title="URL Shortener Microservice", version="1.0.0")
    app.add_middleware(RequestLoggerMiddleware)

    # Include API routes
    app.include_router(short_router)

    # Serve the frontend folder at /frontend
    app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

    # Root (/) should serve index.html from frontend
    @app.get("/")
    def read_root():
        index_path = os.path.join("frontend", "index.html")
        return FileResponse(index_path)

    return app

app = create_app()
init_db()
