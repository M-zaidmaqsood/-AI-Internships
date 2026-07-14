import os
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas, auth
from app.database import get_db

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/logs")
def view_system_logs(_admin: models.User = Depends(auth.require_admin)):
    log_file = "logs/app.log"
    if not os.path.exists(log_file):
        return {"logs": "No log file found."}

    # Return the last 200 lines of logs for the admin dashboard
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            last_lines = lines[-200:]
            return {"logs": "".join(last_lines)}
    except Exception as e:
        return {"logs": f"Error reading log file: {str(e)}"}


@router.get("/users", response_model=list[schemas.UserOut])
def list_all_users(db: Session = Depends(get_db), _admin: models.User = Depends(auth.require_admin)):
    return db.query(models.User).all()


@router.get("/documents", response_model=list[schemas.DocumentOut])
def list_all_documents(db: Session = Depends(get_db), _admin: models.User = Depends(auth.require_admin)):
    return db.query(models.Document).all()


@router.get("/stats")
def platform_stats(db: Session = Depends(get_db), _admin: models.User = Depends(auth.require_admin)):
    total_users = db.query(models.User).count()
    total_documents = db.query(models.Document).count()
    total_analyzed = db.query(models.Document).filter(models.Document.status == "analyzed").count()
    total_risk_flags = db.query(models.RiskFlag).count()

    return {
        "total_users": total_users,
        "total_documents": total_documents,
        "total_analyzed": total_analyzed,
        "total_risk_flags": total_risk_flags,
    }
