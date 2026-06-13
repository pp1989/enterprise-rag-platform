from fastapi import APIRouter, Depends, Request, UploadFile
from httpx import request
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, get_db
from app.services.ingestion.upload_service import UploadService
from urllib.parse import urlparse, parse_qs
from app.core.dependencies import get_current_user

docsrouter = APIRouter(
    prefix="/documents",
    tags=["documents"],
    dependencies=[Depends(get_current_user)]
)
@docsrouter.post("/upload")
async def upload_document(file: UploadFile, request:Request, db:Session = Depends(get_db)):
    headers_dict = dict(request.headers)
    upload_service = UploadService(db)
    print("Received file:===>", headers_dict.get("authorization"),flush=True)
    return await upload_service.upload_document_process(file=file, request=request)

@docsrouter.get("/{document_id}")
async def get_document(document_id: int, db: Session = Depends(get_db)):
    # Placeholder for document retrieval logic
    upload_service = UploadService(db)
    return upload_service.get_document_by_id(document_id)

@docsrouter.post("/search")
async def search_documents(query, db: Session = Depends(get_db)):
    print(f"Received search query: {query}")
    # Placeholder for document search logic
    upload_service = UploadService(db)
    return await upload_service.search_documents(query=query, top_k=3) 
