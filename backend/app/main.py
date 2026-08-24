from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import decks, cards, review, users
from app.core.config import settings

app = FastAPI(
    title="Japanese Learning App API",
    description="Backend API for Japanese learning app",
    version="0.1.0",
)

# Allow the frontend (running on a different port) to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route groups
app.include_router(decks.router, prefix="/decks", tags=["Decks"])
app.include_router(cards.router, prefix="/cards", tags=["Cards"])
app.include_router(review.router, prefix="/review", tags=["Review"])
app.include_router(users.router, prefix="/users", tags=["Users"])


@app.get("/")
def read_root():
    return {"message": "Japanese Learning App API is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


