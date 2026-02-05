"""Celery task for running the recommendation pipeline asynchronously."""

import json
import uuid

import structlog

from app.workers.celery_app import celery_app

logger = structlog.get_logger()


@celery_app.task(name="app.workers.tasks.recommendation.run_pipeline_task", bind=True)
def run_pipeline_task(self, session_id: str):
    """Run the full recommendation pipeline as a background task."""
    from app.db.session import SessionLocal
    from app.db.models import Questionnaire, Recommendation, SoilReport
    from app.db.models import Session as DBSession
    from app.engine.pipeline import RecommendationPipeline
    from app.knowledge import catalog
    from app.pdf.generator import pdf_generator
    from app.schemas.questionnaire import QuestionnaireInput
    from app.schemas.soil import SimpleSoilInput
    from app.services.llm import llm_service

    catalog.load()

    db = SessionLocal()
    try:
        session = db.query(DBSession).filter(DBSession.id == uuid.UUID(session_id)).first()
        if not session:
            logger.error("Session not found", session_id=session_id)
            return {"status": "error", "detail": "Session not found"}

        questionnaire_row = (
            db.query(Questionnaire)
            .filter(Questionnaire.session_id == uuid.UUID(session_id))
            .order_by(Questionnaire.created_at.desc())
            .first()
        )
        soil_row = (
            db.query(SoilReport)
            .filter(SoilReport.session_id == uuid.UUID(session_id))
            .order_by(SoilReport.created_at.desc())
            .first()
        )

        if not questionnaire_row or not soil_row:
            session.status = "failed"
            db.commit()
            return {"status": "error", "detail": "Missing questionnaire or soil data"}

        questionnaire = QuestionnaireInput(**questionnaire_row.data)
        soil = SimpleSoilInput(**soil_row.data)

        pipeline = RecommendationPipeline()
        output, rule_trace = pipeline.run(questionnaire, soil, session_id=session_id)

        products_data = {
            r.product_slug: catalog.get_by_slug(r.product_slug) or {}
            for r in output.recommendations
        }
        narrative = llm_service.generate_narrative_sections(
            output.recommendations, questionnaire, soil, products_data
        )

        pdf_path = None
        if pdf_generator.is_available:
            try:
                pdf_path = pdf_generator.generate(output, questionnaire, soil, narrative)
            except Exception as e:
                logger.warning("PDF generation failed in worker", error=str(e))

        rec = Recommendation(
            id=uuid.uuid4(),
            session_id=uuid.UUID(session_id),
            products=[r.model_dump(mode="json") for r in output.recommendations],
            rule_trace=rule_trace,
            narrative_sections=json.dumps(narrative),
            pdf_path=str(pdf_path) if pdf_path else None,
            scoring_confidence=output.scoring_confidence,
        )
        db.add(rec)
        session.status = "completed"
        db.commit()

        logger.info("Pipeline task completed", session_id=session_id, recommendations=len(output.recommendations))
        return {
            "status": "completed",
            "recommendation_id": str(rec.id),
            "recommendation_count": len(output.recommendations),
        }

    except Exception as e:
        logger.error("Pipeline task failed", session_id=session_id, error=str(e))
        try:
            session = db.query(DBSession).filter(DBSession.id == uuid.UUID(session_id)).first()
            if session:
                session.status = "failed"
                db.commit()
        except Exception:
            pass
        raise
    finally:
        db.close()
