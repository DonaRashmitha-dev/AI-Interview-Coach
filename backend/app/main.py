from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import create_tables
from app.api import health, questions, reviews, progress, mock
from app.api import personalize

app = FastAPI(title="AI Interview Coach", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(questions.router)
app.include_router(reviews.router)
app.include_router(progress.router)
app.include_router(mock.router)
app.include_router(personalize.router)

@app.on_event("startup")
def startup():
    create_tables()