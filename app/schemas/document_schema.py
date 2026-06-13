from pydantic import BaseModel

class DocumentSchema(BaseModel):
    id: str
    tenant_id: str
    filename: str
    file_url: str
    status: str
    uploaded_by: str
    created_at: str
    updated_at: str
    
class DocumentSearchQuery(BaseModel):
    query: str
    top_k: int = 3
        