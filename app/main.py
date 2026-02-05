from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.knowledge import catalog

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Loading product catalog...")
    catalog.load()
    logger.info("Application ready")
    yield
    # Shutdown
    logger.info("Application shutting down")


app = FastAPI(
    title="Yield Innovations Recommendation Engine",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
from app.api.routes.products import router as products_router
from app.api.routes.recommendations import router as recommendations_router
from app.api.routes.sessions import router as sessions_router

app.include_router(sessions_router, prefix="/api")
app.include_router(recommendations_router, prefix="/api")
app.include_router(products_router, prefix="/api")


@app.get("/health")
async def health():
    from app.pdf.generator import pdf_generator

    return {
        "status": "ok",
        "products_loaded": len(catalog.products),
        "pdf_available": pdf_generator.is_available,
    }
