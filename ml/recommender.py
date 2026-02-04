from __future__ import annotations

from dataclasses import dataclass
from difflib import get_close_matches
from pathlib import Path
from typing import Iterable

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import linear_kernel


@dataclass(frozen=True)
class Recommendation:
    movieId: int
    title: str
    genres: str
    similarity: float
    rating_count: int
    rating_mean: float


class MovieRecommender:
    def __init__(self, model_path: str | Path = "ml/model.pkl") -> None:
        model = joblib.load(model_path)

        self.vectorizer = model["vectorizer"]
        self.tfidf_matrix = model["tfidf_matrix"]
        self.movies: pd.DataFrame = model["movies"]
        self.trained_at = model.get("trained_at")

        self._title_to_indices: dict[str, list[int]] = {}
        for idx, title in self.movies["title"].items():
            key = self.normalize_title(title)
            self._title_to_indices.setdefault(key, []).append(idx)

        self._all_titles = self.movies["title"].tolist()

    @staticmethod
    def normalize_title(title: str) -> str:
        return " ".join(title.lower().strip().split())

    def _pick_index(self, title: str) -> int:
        key = self.normalize_title(title)
        if key in self._title_to_indices:
            indices = self._title_to_indices[key]
            if len(indices) == 1:
                return indices[0]

            subset = self.movies.loc[indices].copy()
            subset = subset.sort_values(["rating_count", "rating_mean"], ascending=False)
            return int(subset.index[0])

        suggestions = get_close_matches(title, self._all_titles, n=5, cutoff=0.6)
        if suggestions:
            raise ValueError(f"Unknown title. Did you mean: {', '.join(suggestions)}?")
        raise ValueError("Unknown title. Please check spelling or try another movie.")

    def _top_indices(self, scores: np.ndarray, n: int) -> Iterable[int]:
        k = min(n, scores.size)
        if k == 0:
            return []

        candidate = np.argpartition(-scores, range(k))[:k]
        ordered = candidate[np.argsort(-scores[candidate])]
        return ordered.tolist()

    def recommend(self, title: str, n: int = 10) -> list[Recommendation]:
        if n <= 0:
            return []

        idx = self._pick_index(title)
        query_vector = self.tfidf_matrix[idx]
        scores = linear_kernel(query_vector, self.tfidf_matrix).flatten()

        scores[idx] = -1.0
        top_indices = self._top_indices(scores, n)

        results: list[Recommendation] = []
        for rec_idx in top_indices:
            row = self.movies.iloc[rec_idx]
            results.append(
                Recommendation(
                    movieId=int(row["movieId"]),
                    title=str(row["title"]),
                    genres=str(row["genres"]),
                    similarity=float(scores[rec_idx]),
                    rating_count=int(row["rating_count"]),
                    rating_mean=float(row["rating_mean"]),
                )
            )

        return results
