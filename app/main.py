from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers

from app.api.routes.auth import router as auth_router
from app.api.routes.workspaces import router as workspace_router
from app.api.routes.documents import router as document_router
from app.api.routes.conversations import router as conversation_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Agentic Knowledge and Research Intelligence Platform"
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router, prefix=settings.API_PREFIX)

app.include_router(workspace_router, prefix=settings.API_PREFIX)

app.include_router(document_router, prefix=settings.API_PREFIX)

app.include_router(conversation_router,prefix=settings.API_PREFIX)
@app.get("/")
def root():
    return {"message": "Welcome to NexusAI API"}


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }
