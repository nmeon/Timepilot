from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.project import Project
from app.models.session import TimeSession
from app.schemas.session import SessionCreate, SessionRead, SessionStop

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/start", response_model=SessionRead, status_code=201)
def start_session(payload: SessionCreate, db: Session = Depends(get_db)):
    project = db.get(Project, payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    session = TimeSession(**payload.model_dump())
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.post("/{session_id}/stop", response_model=SessionRead)
def stop_session(session_id: int, payload: SessionStop, db: Session = Depends(get_db)):
    session = db.get(TimeSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    if session.ended_at is not None:
        raise HTTPException(status_code=409, detail="Session already stopped.")
    session.ended_at = payload.ended_at or datetime.now(timezone.utc)
    db.commit()
    db.refresh(session)
    return session


@router.get("/", response_model=list[SessionRead])
def list_sessions(project_id: int | None = None, db: Session = Depends(get_db)):
    query = select(TimeSession).order_by(TimeSession.started_at.desc())
    if project_id is not None:
        query = query.where(TimeSession.project_id == project_id)
    return db.scalars(query).all()


@router.get("/{session_id}", response_model=SessionRead)
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = db.get(TimeSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    return session


@router.delete("/{session_id}", status_code=204)
def delete_session(session_id: int, db: Session = Depends(get_db)):
    session = db.get(TimeSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    db.delete(session)
    db.commit()
