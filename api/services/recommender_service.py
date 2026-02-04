from __future__ import annotations

from ml.recommender import MovieRecommender, Recommendation

from api.core.config import MODEL_PATH


class RecommenderService:
    def __init__(self, model_path: str) -> None:
        self._model_path = model_path
        self._recommender: MovieRecommender | None = None

    @property
    def ready(self) -> bool:
        return self._recommender is not None

    def load(self) -> None:
        self._recommender = MovieRecommender(self._model_path)

    def recommend(self, title: str, n: int) -> list[Recommendation]:
        if self._recommender is None:
            raise RuntimeError("Recommender not loaded.")
        return self._recommender.recommend(title, n=n)


recommender_service = RecommenderService(str(MODEL_PATH))
