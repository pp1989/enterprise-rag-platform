from fastapi import FastAPI
from app.core.logging import logger
from app.core.exceptions import global_exception_handler
from app.core.database import Base, engine
from app.api.v1.auth import router
from app.models.user import User
from app.models.tenant import Tenant

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Enterprise Rag Platform",
    description="This is a API built with FastAPI.",
    version="1.0.0"
)
app.include_router(router)
app.add_exception_handler(Exception, global_exception_handler)

logger.info("Application started-logging is configured.")

# @app.on_event("startup")
# def configure_database():
#     Base.metadata.create_all(bind=engine)

# @app.get("/")
# def read_root():
#     return {"status": "Database is connected and ready!"}

@app.get("/health")
def health_check():
    return {"status": "ok"}