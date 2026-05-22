from fastapi import FastAPI
from app.core.logging import logger
from app.core.exceptions import global_exception_handler
app = FastAPI(
    title="Enterprise Rag Platform",
    description="This is a API built with FastAPI.",
    version="1.0.0"
)
app.add_exception_handler(Exception, global_exception_handler)

logger.info("Application started")


@app.get("/health")
def health_check():
    return {"status": "ok"}
