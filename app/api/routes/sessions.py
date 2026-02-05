"""Session management API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.db.models import Questionnaire, SoilReport
from app.db.models import Session as DBSession
from app.schemas.questionnaire import QuestionnaireInput
from app.schemas.session import SessionCreate, SessionResponse
from app.schemas.soil import SimpleSoilInput

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/", response_model=SessionResponse, status_code=201)
def create_session(body: SessionCreate, db: Session = Depends(get_db)):
    session = DBSession(
        id=uuid.uuid4(),
        farmer_name=body.farmer_name,
        farm_name=body.farm_name,
        status="created",
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return SessionResponse(
        id=str(session.id),
        farmer_name=session.farmer_name,
        farm_name=session.farm_name,
        status=session.status,
        created_at=session.created_at,
        updated_at=session.updated_at,
    )


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: uuid.UUID, db: Session = Depends(get_db)):
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionResponse(
        id=str(session.id),
        farmer_name=session.farmer_name,
        farm_name=session.farm_name,
        status=session.status,
        created_at=session.created_at,
        updated_at=session.updated_at,
    )


@router.post("/{session_id}/questionnaire", status_code=201)
def submit_questionnaire(
    session_id: uuid.UUID,
    body: QuestionnaireInput,
    db: Session = Depends(get_db),
):
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Update session with farmer info from questionnaire
    session.farmer_name = body.farmer_name
    session.farm_name = body.farm_name

    questionnaire = Questionnaire(
        id=uuid.uuid4(),
        session_id=session_id,
        data=body.model_dump(mode="json"),
    )
    db.add(questionnaire)
    session.status = "questionnaire_submitted"
    db.commit()
    return {"status": "ok", "questionnaire_id": str(questionnaire.id)}


@router.post("/{session_id}/soil", status_code=201)
def submit_soil(
    session_id: uuid.UUID,
    body: SimpleSoilInput,
    db: Session = Depends(get_db),
):
    session = db.query(DBSession).filter(DBSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    soil_report = SoilReport(
        id=uuid.uuid4(),
        session_id=session_id,
        data=body.model_dump(mode="json"),
    )
    db.add(soil_report)
    session.status = "soil_submitted"
    db.commit()
    return {"status": "ok", "soil_report_id": str(soil_report.id)}
