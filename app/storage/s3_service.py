from typing import Dict, Optional
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import HTTPException, status
from app.core.config import get_settings
from botocore.config import Config
from datetime import datetime
from app.core.logging import logger
import fitz  # PyMuPDF for PDF processing

settings = get_settings()

class S3Service:
    def __init__(self, region_name: Optional[str] = None) -> None:  
            self.s3_client = boto3.client(
        "s3",
    #  region_name=settings.region_name 
    # aws_session_token=settings.AWS_SESSION_TOKEN, 
        endpoint_url=settings.B2_ENDPOINT_URL,          # Maps to your B2 Endpoint
        aws_access_key_id=settings.B2_KEY_ID,       # Maps to your B2 Key ID
        aws_secret_access_key=settings.B2_APPLICATION_KEY_ID, # Maps to your B2 Application Key
        config=Config(signature_version="s3v4")
       )    
            self.bucket_name = settings.B2_BUCKET_NAME
 
    def upload_file(self, file, key, current_user) -> Dict:
        try:
            key=f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}_{current_user['user_id']}"
            self.s3_client.upload_fileobj(file.file, settings.B2_BUCKET_NAME, key, ExtraArgs={"ContentType": file.content_type})
            return {
                "bucket": settings.B2_BUCKET_NAME,
                 "key": key,
                 "file_name": file.filename,
                 "content_type": file.content_type
}
        except Exception as e:
            logger.info("Error processing PDF file", error=str(e))
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="An error occurred while processing the PDF file.")
        
        except (BotoCoreError, ClientError) as exc:
            raise RuntimeError(f"Failed to upload file {file.filename} to S3: {exc}") from exc
    
    def download_file(self, file_url) -> bytes:
        try:
            # response = "https://dump-bucket-praveen.s3.us-east-005.backblazeb2.com/2026-06-03_18-52-10_8b76bc1f-64f8-4193-9935-d6cde3f4f607"
            response = self.s3_client.get_object(
            Bucket="dump-bucket-praveen",
            Key="2026-06-04_00-22-28_8b76bc1f-64f8-4193-9935-d6cde3f4f607"
            # Key="2026-06-04_00-22-28_8b76bc1f-64f8-4193-9935-d6cde3f4f607"
            )
            # Key="4_z7ad594a5fc1962fc93e10e1d_f115bd6d9679776e2_d20260603_m135958_c005_v0501040_t0013_u01780495198729"
            # response = file_url
            print(f"Downloading file from URL: {response}")
            print(type(response['Body']))
            pdf_bytes = response['Body'].read()
            print(type(pdf_bytes))
            print(len(pdf_bytes))
            doc = fitz.open(
                stream=pdf_bytes,
                filetype="pdf"
            )
             # 2. Use a list to collect text from ALL pages
            all_pages_text = []
    
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                page_text = page.get_text()
        
              # Only add pages that actually contain text characters
                if page_text.strip():
                    all_pages_text.append(page_text)
                    print("Pages:", len(doc))
                    # print("Pages text:", all_pages_text[0])
            doc.close()
            entire_document_text = "\n--- PAGE BREAK ---\n".join(all_pages_text)
            # print(f"Successfully extracted {len(all_pages_text)} pages.")
            return entire_document_text
        except (BotoCoreError, ClientError) as exc:
            raise RuntimeError(f"Failed to download file with key {file_url} from S3: {exc}") from exc
        