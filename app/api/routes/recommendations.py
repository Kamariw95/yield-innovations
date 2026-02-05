"""Recommendation pipeline API routes."""

import json
import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.db.models import Questionnaire, Recommendation, SoilReport
from app.db.models import Session as DBSession
from app.engine.pipeline import RecommendationPipeline
from app.knowledge import catalog
from app.pdf.generator import pdf_generator
from app.schemas.questionnaire import QuestionnaireInput
from app.schemas.recommendation import RecommendationOutput
from app.schemas.session import RecommendationRunRequest
from app.schemas.soil import SimpleSoilInput
from app.services.llm import llm_service

router = APIRouter(prefix="/sessions", tags=["recommendations"])


@router.post("/{session_id}/run")
def run_recommendation(
    session_id: uuid.UUID,
    body: RecommendationRunRequest | None = None,
    db: Session = Depends(get_db),
):
    """Run the recommendation pipeline for a session.

    Requires both questionnaire and soil data to be submitted first.
    Runs synchronously for local dev (no Celery dispatch).
    """
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get latest questionnaire and soil report
    questionnaire_row = (
        db.query(Questionnaire)
        .filter(Questionnaire.session_id == session_id)
        .order_by(Questionnaire.created_at.desc())
        .first()
    )
    if not questionnaire_row:
        raise HTTPException(status_code=400, detail="No questionnaire submitted for this session")

    soil_row = (
        db.query(SoilReport)
        .filter(SoilReport.session_id == session_id)
        .order_by(SoilReport.created_at.desc())
        .first()
    )
    if not soil_row:
        raise HTTPException(status_code=400, detail="No soil data submitted for this session")

    # Parse stored data back into schemas
    questionnaire = QuestionnaireInput(**questionnaire_row.data)
    soil = SimpleSoilInput(**soil_row.data)

    # Check for async mode (Celery dispatch)
    if body and body.async_mode:
        try:
            from app.workers.tasks.recommendation import run_pipeline_task

            task = run_pipeline_task.delay(str(session_id))
            session.status = "running"
            db.commit()
            return {"status": "queued", "task_id": task.id}
        except Exception:
            pass  # Fall through to synchronous execution

    # Run pipeline synchronously
    session.status = "running"
    db.commit()

    pipeline = RecommendationPipeline()
    output, rule_trace = pipeline.run(questionnaire, soil, session_id=str(session_id))

    # Generate narrative sections
    products_data = {r.product_slug: catalog.get_by_slug(r.product_slug) or {} for r in output.recommendations}
    narrative = llm_service.generate_narrative_sections(
        output.recommendations, questionnaire, soil, products_data
    )
    output.narrative_sections = narrative

    # Generate PDF if WeasyPrint is available
    pdf_path = None
    if pdf_generator.is_available:
        try:
            pdf_path = pdf_generator.generate(output, questionnaire, soil, narrative)
        except Exception as e:
            import structlog

            structlog.get_logger().warning("PDF generation failed", error=str(e))

    # Store recommendation (narrative as JSON string for safe serialization)
    rec = Recommendation(
        id=uuid.uuid4(),
        session_id=session_id,
        products=[r.model_dump(mode="json") for r in output.recommendations],
        rule_trace=rule_trace,
        narrative_sections=json.dumps(narrative),
        pdf_path=str(pdf_path) if pdf_path else None,
        scoring_confidence=output.scoring_confidence,
    )
    db.add(rec)
    session.status = "completed"
    db.commit()

    return {
        "status": "completed",
        "recommendation_id": str(rec.id),
        "recommendation_count": len(output.recommendations),
        "scoring_confidence": output.scoring_confidence,
        "pdf_available": pdf_path is not None,
    }


@router.get("/{session_id}/recommendation", response_model=RecommendationOutput)
def get_recommendation(session_id: uuid.UUID, db: Session = Depends(get_db)):
    """Get the recommendation results for a session."""
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    rec = (
        db.query(Recommendation)
        .filter(Recommendation.session_id == session_id)
        .order_by(Recommendation.created_at.desc())
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="No recommendation found for this session")

    from app.schemas.recommendation import ProductRecommendation

    recommendations = [ProductRecommendation(**p) for p in rec.products]

    return RecommendationOutput(
        session_id=str(session_id),
        recommendations=recommendations,
        rule_trace=rec.rule_trace or {},
        narrative_sections=json.loads(rec.narrative_sections) if rec.narrative_sections else None,
        scoring_confidence=rec.scoring_confidence or 0.0,
    )


@router.get("/{session_id}/pdf")
def get_pdf(session_id: uuid.UUID, db: Session = Depends(get_db)):
    """Download the recommendation PDF for a session."""
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    rec = (
        db.query(Recommendation)
        .filter(Recommendation.session_id == session_id)
        .order_by(Recommendation.created_at.desc())
        .first()
    )
    if not rec or not rec.pdf_path:
        raise HTTPException(status_code=404, detail="No PDF available for this session")

    from pathlib import Path

    pdf_path = Path(rec.pdf_path)
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="PDF file not found on disk")

    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=pdf_path.name,
    )
