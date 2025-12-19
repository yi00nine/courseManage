import logging
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse,Response
from app.core.config import settings
from app.startup.migrate import DatabaseMigrate
from app.api.api_v1.api import api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

# DIST_DIR = os.path.join(
#     os.path.dirname(os.path.abspath(__file__)), 
#     os.pardir,  
#     "dist" 
# )
# DIST_DIR = os.path.normpath(DIST_DIR)

# if not os.path.exists(DIST_DIR):
#     os.makedirs(DIST_DIR)
#     logging.warning(f"前端dist目录不存在，已自动创建: {DIST_DIR}")



# app.mount(
#     "/assets", 
#     StaticFiles(directory=os.path.join(DIST_DIR, "assets"), html=False), 
#     name="assets"
# )

# @app.get("/{full_path:path}")
# async def serve_spa(full_path: str):
#     index_path = os.path.join(DIST_DIR, "index.html")
#     if os.path.exists(index_path):
#         return FileResponse(index_path)
#     return Response("Not found", status_code=404)


@app.on_event("startup")
async def startup_event():
    print(settings.get_database_url)
    migrator = DatabaseMigrate(settings.get_database_url)
    migrator.run_migrations()

@app.get("/")
def root():
    return {"message": "Welcome to RAG Web UI API"}


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "version": settings.VERSION,
    }
