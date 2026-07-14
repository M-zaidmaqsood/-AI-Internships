import os
import uuid
import shutil

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app import models, schemas, auth
from app.database import get_db
from app.config import settings
from app.services import extraction, semantic_search, llm, reports

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}


@router.post("/upload", response_model=schemas.DocumentOut, status_code=201)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    doc_id = uuid.uuid4()
    saved_filename = f"{doc_id}{ext}"
    saved_path = os.path.join(settings.UPLOAD_DIR, saved_filename)

    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    document = models.Document(
        id=doc_id,
        owner_id=current_user.id,
        filename=file.filename,
        file_path=saved_path,
        file_type=ext.lstrip("."),
        status="uploaded",
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


@router.get("", response_model=list[schemas.DocumentOut])
def list_documents(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return db.query(models.Document).filter(models.Document.owner_id == current_user.id).all()


def _get_owned_document(doc_id: uuid.UUID, db: Session, current_user: models.User) -> models.Document:
    document = db.query(models.Document).filter(models.Document.id == doc_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if document.owner_id != current_user.id and current_user.role != models.UserRole.admin:
        raise HTTPException(status_code=403, detail="Not authorized to access this document")
    return document


@router.get("/{doc_id}", response_model=schemas.DocumentOut)
def get_document(doc_id: uuid.UUID, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return _get_owned_document(doc_id, db, current_user)


@router.post("/{doc_id}/analyze", response_model=schemas.AnalysisOut)
def analyze_document(doc_id: uuid.UUID, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    document = _get_owned_document(doc_id, db, current_user)

    try:
        document.status = "processing"
        db.commit()

        # 1. Extract text
        text = extraction.extract_text(document.file_path)
        document.extracted_text = text

        # 2. Chunk + build FAISS index for semantic search / RAG Q&A
        chunks = extraction.chunk_text(text)
        index_dir = os.path.join("faiss_index", str(document.id))
        if chunks:
            semantic_search.build_index(chunks, index_dir)
            document.faiss_index_path = index_dir

        # 3. Run LLM risk analysis + compliance scoring
        result = llm.analyze_contract(text)

        # 4. Persist analysis + risk flags
        existing_analysis = db.query(models.AnalysisResult).filter(models.AnalysisResult.document_id == document.id).first()
        if existing_analysis:
            db.delete(existing_analysis)
            db.commit()

        analysis = models.AnalysisResult(
            document_id=document.id,
            summary=result.get("summary"),
            compliance_score=result.get("compliance_score"),
            overall_risk_level=result.get("overall_risk_level"),
        )
        db.add(analysis)

        db.query(models.RiskFlag).filter(models.RiskFlag.document_id == document.id).delete()
        for flag in result.get("risk_flags", []):
            db.add(models.RiskFlag(
                document_id=document.id,
                clause_text=flag.get("clause_text", ""),
                risk_level=flag.get("risk_level", "medium"),
                category=flag.get("category"),
                explanation=flag.get("explanation", ""),
            ))

        document.status = "analyzed"
        db.commit()
        db.refresh(analysis)
        return analysis

    except Exception as e:
        document.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/{doc_id}/analysis", response_model=schemas.AnalysisOut)
def get_analysis(doc_id: uuid.UUID, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    document = _get_owned_document(doc_id, db, current_user)
    if not document.analysis:
        raise HTTPException(status_code=404, detail="No analysis found for this document. Run /analyze first.")
    return document.analysis


@router.post("/{doc_id}/ask", response_model=schemas.QAResponse)
def ask_question(doc_id: uuid.UUID, request: schemas.QARequest, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    document = _get_owned_document(doc_id, db, current_user)
    if not document.faiss_index_path:
        raise HTTPException(status_code=400, detail="Document has not been analyzed yet. Run /analyze first.")

    results = semantic_search.search_index(document.faiss_index_path, request.question, top_k=5)
    if not results:
        return schemas.QAResponse(answer="No relevant content found in this document.", sources=[])

    context_chunks = [r["text"] for r in results]
    answer = llm.answer_question(request.question, context_chunks)
    return schemas.QAResponse(answer=answer, sources=context_chunks)


@router.get("/{doc_id}/report")
def download_report(
    doc_id: uuid.UUID,
    format: str = "pdf",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    document = _get_owned_document(doc_id, db, current_user)
    if not document.analysis:
        raise HTTPException(status_code=400, detail="Document has not been analyzed yet. Run /analyze first.")

    summary = document.analysis.summary
    compliance_score = document.analysis.compliance_score
    overall_risk_level = document.analysis.overall_risk_level
    risk_flags = document.risk_flags

    if format.lower() == "pdf":
        report_buffer = reports.generate_pdf_report(
            filename=document.filename,
            summary=summary,
            compliance_score=compliance_score,
            overall_risk_level=overall_risk_level,
            risk_flags=risk_flags
        )
        media_type = "application/pdf"
        out_filename = f"report_{doc_id}.pdf"
    elif format.lower() == "docx":
        report_buffer = reports.generate_docx_report(
            filename=document.filename,
            summary=summary,
            compliance_score=compliance_score,
            overall_risk_level=overall_risk_level,
            risk_flags=risk_flags
        )
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        out_filename = f"report_{doc_id}.docx"
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Supported formats: pdf, docx")

    return StreamingResponse(
        report_buffer,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={out_filename}"}
    )


@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: uuid.UUID, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    document = _get_owned_document(doc_id, db, current_user)

    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    if document.faiss_index_path and os.path.exists(document.faiss_index_path):
        shutil.rmtree(document.faiss_index_path, ignore_errors=True)

    db.delete(document)
    db.commit()
