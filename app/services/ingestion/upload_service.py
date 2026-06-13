import boto3
from fastapi import  Depends, HTTPException
import numpy as np
from pyparsing import results
from sqlalchemy.orm import Session
from starlette import status
from app.core.dependencies import get_current_user, get_db
from app.core.logging import logger
from app.core.config import get_settings
from botocore.config import Config
from datetime import datetime
from app.repositories.document_repository import DocumentRepository
# from  app.services.ingestion.pdf_extraction_service import PDFExtractionService
from app.services.ingestion import embedding_service
from app.services.ingestion.ingestion_service_manager import IngestionServiceManager
from app.services.ingestion.embedding_service import GoogleGeminiEmbeddingService

from app.storage.s3_service import S3Service
from app.storage.cloud_auth_service import CloudAuthService
from app.services.ingestion.vector_service import PineConeVectorService

settings = get_settings()
# pdf_extraction_service = PDFExtractionService()
# ingestion_service_manager = IngestionServiceManager()
class UploadService:
    def __init__(self, db):
        self.db = db
        self.s3_service = S3Service()
        self.cloud_auth_service = CloudAuthService()
        self.document_repo = DocumentRepository(db) 
        # self.pdf_extraction_service = PDFExtractionService()
        self.ingestion_service_manager = IngestionServiceManager(db)
        self.embedding_service = GoogleGeminiEmbeddingService()
        self.vector_service = PineConeVectorService()
        # self.bucket_name = settings.B2_BUCKET_NAME
        # self.endpoint_url = settings.B2_ENDPOINT_URL
        # self.access_key = settings.B2_KEY_ID
        # self.secret_key = settings.B2_APPLICATION_KEY_ID
        
 
    async def upload_document_process(self, file, request):
        try:
            # Placeholder for PDF processing logic
            logger.info(f"Processing PDF file: {file.filename}")
            # logger.info("processing_pdf", file_name=file)
            # Read the first 4 bytes to check the file signature
            header = await file.read(4)
            await file.seek(0)  # CRITICAL: Reset file pointer so it can be read again later
            print(f"File header: {header}")
            # Standard PDFs always start with b'%PDF'
            if header != b"%PDF":
                raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded file is not a valid PDF layout."
            )
            
            request_headers = dict(request.headers)
            authorization_header = request_headers.get("authorization")
            token = authorization_header.split(" ")[1] if authorization_header else None
            if not token:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="token is missing or invalid."
                    )
                    
            current_user = get_current_user(token=token)
            print(f"Current user details:===>", current_user) 
            key=f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}_{current_user['user_id']}"
            
            # uploaded_file = self.s3_service.upload_file(
            #     file=file,
            #     key=key,
            #     current_user=current_user
            # )
            
            file_url = (f"https://{settings.B2_BUCKET_NAME}"f".s3.us-east-005.backblazeb2.com/{key}")
            # document = self.document_repo.create_document(
            #     content="",
            #     filename=file.filename,
            #     file_url=file_url,
            #     name=current_user["name"],
            #     tenant_id=current_user["tenant_id"],
            #     uploaded_by=current_user["user_id"]
            #     status="UPLOADED"
            # )  
            
            # pass backgroud task
            # celery.send_task("ingest_document",args=[str("c88bdb55-15e2-42fc-a599-4a3a4f7f4ec4")]) 
            # celery.send_task("ingest_document",args=[str(document.id)]) 
            # this is only for testing purpose, we will remove the line.
            # document_retrived =  self.document_repo.get_document("c88bdb55-15e2-42fc-a599-4a3a4f7f4ec4")  
            # document = await self.document_repo.get_document(document_id)
            # print(f"Document record created: {document_retrived}")
            # pdf_extraction_service.extract_text_from_pdf(file_url)
            ingestion_result = await self.ingestion_service_manager.process("c88bdb55-15e2-42fc-a599-4a3a4f7f4ec4")
            # ingestion_result = self.ingestion_service_manager.process(document_retrived.id)
            

            
            # print(f"Document record created: {document}")
            # get_document = self.document_repo.get_document("c88bdb55-15e2-42fc-a599-4a3a4f7f4ec4")
            # get_document = self.document_repo.get_document(document.id)
            # print(f"Retrieved document from DB: {get_document}")
            # getfile = self.s3_service.download_file(file_url)
            # getfile = self.cloud_auth_service.download_file(document.filename)
            # print(f"Retrieved file content: {getfile[:100]}")  # Print first 100 bytes of the file content
            return {
                "document": ingestion_result,
                "document_id": "document.id",
                "filename": file.filename,
                "file_url": file_url,
                "message": "File uploaded successfully"
            }
        except Exception as e:
                logger.error(f"Error processing PDF upload: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="An error occurred while processing the PDF file."
                )
                
    async def get_document_by_id(self, document_id):
        try:
            document = await self.document_repo.get_document(document_id)
            if not document:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Document not found."
                )
            return document
        except Exception as e:
            logger.error(f"Error retrieving document: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while retrieving the document."
            )            
    
    async def search_documents(self, query :str, top_k:int):
        try:
            print(f"Searching documents with query: {query} and top_k: {top_k}")
            query_embedding = self.embedding_service.embed_texts([query])[0]
            # print(f"Query embedding: {query_embedding}")
            # print(f"Index:> {index}")
            # print(f"Type of index: {type(index)}")
            search_result = self.vector_service.search(query_embedding=query_embedding, top_k=top_k)
            results = []
            for match in search_result.matches:
                if match.score >= 0.60:  # Adjust the threshold as needed
                    results.append(
                    {
            "id": match.id,
            "score": match.score,
            "text": match.metadata.get("text"),
            "document_id": match.metadata.get("document_id"),
            "chunk_index": match.metadata.get("chunk_index")
            })
            # return results
            # Next Step 
            texts = []

            for match in search_result.matches:
                texts.append(
                    match.metadata["text"]
                )
            context = "\n\n".join(texts)
            # print(f"Context for generation: {context}")
            # print(f"Context for generation: {results}")
            generate_content = self.embedding_service.generate_content(query=query, context=context)
              
            return generate_content
            # search_result = await index.query(
            #     vector=query_embedding, top_k=top_k,include_metadata=True)
            # print(f"Search results: {search_result}")
            # return results
            # return vector_store.search(query_embedding, top_k=top_k)
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while searching for documents."
            )
                
    

    