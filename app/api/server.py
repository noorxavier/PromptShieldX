from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.detection.ensemble_detector import EnsembleDetector


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n======================================")
    print("          PROMPTSHIELD X API")
    print("======================================")

    print("Loading detection engines...")
    app.state.detector = EnsembleDetector()

    print("Detection engines initialized.")
    print("API is ready.")

    yield

    print("Shutting down PromptShield X API...")


app = FastAPI(
    title="PromptShield X API",
    description="AI-powered prompt injection detection system",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "name": "PromptShield X",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs"
    }