from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Query
from app.api.chat_router import router as chat_router
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="Rag Chatbot",
    description="Product Searching Assistance Chatbot"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers= ["*"]
)


app.include_router(chat_router, prefix="/api")

@app.get("/")
def test():
    return {
        "status": "online",
        "message": "Welcome to my Chatbot"
    }