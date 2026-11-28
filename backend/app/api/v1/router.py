from fastapi import APIRouter

from app.api.v1 import auth, careers, chat, documents, ocr, profile, progress, reports, roadmaps, skills

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(documents.router)
api_router.include_router(ocr.router)
api_router.include_router(careers.router)
api_router.include_router(skills.router)
api_router.include_router(roadmaps.router)
api_router.include_router(chat.router)
api_router.include_router(progress.router)
api_router.include_router(reports.router)
