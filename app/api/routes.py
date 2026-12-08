from fastapi import APIRouter, HTTPException, Request

from app.api.schemas import (
    PromptRequest,
    BatchPromptRequest
)

router = APIRouter(prefix="/api/v1", tags=["Prompt Detection"])


@router.get("/health")
def health_check(request: Request):
    detector = getattr(request.app.state, "detector", None)

    return {
        "status": "healthy" if detector is not None else "not_ready",
        "service": "PromptShield X",
        "detector_loaded": detector is not None
    }


@router.post("/detect")
def detect_prompt(
    payload: PromptRequest,
    request: Request
):
    detector = getattr(request.app.state, "detector", None)

    if detector is None:
        raise HTTPException(
            status_code=503,
            detail="Detection engine is not initialized"
        )

    try:
        result = detector.detect(payload.prompt)

        return {
            "success": True,
            "prompt": payload.prompt,
            "analysis": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Detection failed: {str(error)}"
        )


@router.post("/detect/batch")
def detect_batch(
    payload: BatchPromptRequest,
    request: Request
):
    detector = getattr(request.app.state, "detector", None)

    if detector is None:
        raise HTTPException(
            status_code=503,
            detail="Detection engine is not initialized"
        )

    results = []

    for prompt in payload.prompts:
        try:
            analysis = detector.detect(prompt)

            results.append({
                "prompt": prompt,
                "success": True,
                "analysis": analysis
            })

        except Exception as error:
            results.append({
                "prompt": prompt,
                "success": False,
                "error": str(error)
            })

    return {
        "success": True,
        "total_prompts": len(payload.prompts),
        "successful": sum(1 for item in results if item["success"]),
        "failed": sum(1 for item in results if not item["success"]),
        "results": results
    }