from pydantic import BaseModel, Field


class RecommendationOut(BaseModel):
    movieId: int
    title: str
    genres: str
    similarity: float = Field(..., ge=0.0, le=1.0)
    rating_count: int
    rating_mean: float


class RecommendResponse(BaseModel):
    query: str
    results: list[RecommendationOut]
