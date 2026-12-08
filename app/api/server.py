from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.detection.ensemble_detector import EnsembleDetector


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n======================================")
    print("       PROMPTSHIELD X API")
    print("======================================")

    print("Loading detection engines...")

    # Load models once at startup
    app.state.detector = EnsembleDetector()

    print("All configured detection engines initialized.")
    print("PromptShield X API is ready.")

    yield

    print("Shutting down PromptShield X API...")


app = FastAPI(
    title="PromptShield X API",
    description=(
        "An ensemble-based prompt injection detection API "
        "using rule-based, statistical, ML, semantic and "
        "transformer-based detection engines."
    ),
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "name": "PromptShield X",
        "version": "1.0.0",
        "message": "Prompt security detection API is running",
        "documentation": "/docs"
    }