from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config.settings import get_settings
from app.exceptions import http_exception_handler, unhandled_exception_handler, validation_exception_handler
from app.routes import admin, ai, auth, dashboard, departments, issues, notifications
from app.services.storage_service import UPLOAD_DIR

settings = get_settings()

app = FastAPI(
    title="CivicLens API",
    description="AI-Powered Civic Issue Reporting & Accountability Platform",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

app.include_router(auth.router)
app.include_router(issues.router)
app.include_router(ai.router)
app.include_router(dashboard.router)
app.include_router(departments.router)
app.include_router(notifications.router)
app.include_router(admin.router)


@app.get("/api/health", tags=["health"])
def health_check() -> dict:
    return {"success": True, "status": "ok"}
