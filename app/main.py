from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.knowledge import catalog, competitor_catalog, product_guide
from app.middleware import create_exception_logging_middleware, setup_exception_handlers

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Loading product catalog...")
    catalog.load()
    logger.info("Loading competitor catalog...")
    competitor_catalog.load()
    logger.info("Loading product guide...")
    product_guide.load()
    logger.info(
        "Application ready",
        products=len(catalog.products),
        competitors=len(competitor_catalog.competitors),
    )
    yield
    # Shutdown
    logger.info("Application shutting down")


app = FastAPI(
    title="Yield Innovations Recommendation Engine",
    version="0.1.0",
    lifespan=lifespan,
)

# Exception handlers for consistent error responses
setup_exception_handlers(app)

# Request logging middleware
create_exception_logging_middleware(app)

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
        "competitors_loaded": len(competitor_catalog.competitors),
        "product_guide_loaded": bool(product_guide.lookup_tables),
        "testimonials_loaded": len(product_guide.testimonials),
        "pdf_available": pdf_generator.is_available,
    }
