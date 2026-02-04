from fastapi import APIRouter, HTTPException, Query

from api.schemas.recommend import RecommendResponse, RecommendationOut
from api.services.recommender_service import recommender_service

router = APIRouter()


@router.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@router.get("/recommend", response_model=RecommendResponse)
def recommend(
    title: str = Query(..., min_length=1),
    n: int = Query(10, ge=1, le=50),
) -> RecommendResponse:
    if not recommender_service.ready:
        raise HTTPException(status_code=503, detail="Model not loaded.")

    try:
        recs = recommender_service.recommend(title, n=n)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return RecommendResponse(
        query=title,
        results=[RecommendationOut(**rec.__dict__) for rec in recs],
    )
