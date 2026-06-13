from app.models.document import Document

class DocumentRepository:
    def __init__(self, db_session):
        self.db_session = db_session

    def create_document(self, tenant_id: str, name: str, content: str, filename: str = None, file_url: str = None, status: str = None, uploaded_by: str = None, created_at: str = None, updated_at: str = None) -> Document:
        new_doc = Document(tenant_id=tenant_id, name=name, content=content, filename=filename, file_url=file_url, status=status, uploaded_by=uploaded_by, created_at=created_at, updated_at=updated_at)
        self.db_session.add(new_doc)
        self.db_session.commit()
        self.db_session.refresh(new_doc)
        return new_doc

    def get_documents_by_tenant(self, tenant_id: str):
        return self.db_session.query(Document).filter(Document.tenant_id == tenant_id).all()
    
    def get_document(self, document_id: int):
        return self.db_session.query(Document).filter(Document.id == document_id).first()
    
    def update_document_content(self, document_id: int, content: str):
        document = self.db_session.query(Document).filter(Document.id == document_id).first()
        if document:
            document.content = content
            self.db_session.commit()
            self.db_session.refresh(document)
        return document
    