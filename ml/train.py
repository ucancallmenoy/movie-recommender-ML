from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


def _build_metadata(movies_df: pd.DataFrame) -> pd.DataFrame:
    if "movieId" not in movies_df.columns or "title" not in movies_df.columns:
        raise ValueError("movies.csv must include movieId and title columns.")

    df = movies_df.copy()
    df["genres"] = df.get("genres", "").fillna("").astype(str).str.replace("|", " ", regex=False)
    df["title"] = df["title"].fillna("").astype(str)

    if "overview" in df.columns:
        df["overview"] = df["overview"].fillna("").astype(str)
    else:
        df["overview"] = ""

    df["text"] = (df["title"] + " " + df["genres"] + " " + df["overview"]).str.strip()
    return df


def _add_rating_stats(movies_df: pd.DataFrame, ratings_df: pd.DataFrame) -> pd.DataFrame:
    if "movieId" not in ratings_df.columns or "rating" not in ratings_df.columns:
        raise ValueError("ratings.csv must include movieId and rating columns.")

    stats = (
        ratings_df.groupby("movieId")["rating"]
        .agg(rating_count="count", rating_mean="mean")
        .reset_index()
    )
    merged = movies_df.merge(stats, on="movieId", how="left")
    merged["rating_count"] = merged["rating_count"].fillna(0).astype(int)
    merged["rating_mean"] = merged["rating_mean"].fillna(0.0).round(3)
    return merged


def _add_tags(movies_df: pd.DataFrame, tags_df: pd.DataFrame) -> pd.DataFrame:
    if "movieId" not in tags_df.columns or "tag" not in tags_df.columns:
        raise ValueError("tags.csv must include movieId and tag columns.")

    tags = tags_df.copy()
    tags["tag"] = tags["tag"].fillna("").astype(str).str.lower()
    tag_text = (
        tags.groupby("movieId")["tag"]
        .apply(lambda series: " ".join(series))
        .reset_index()
        .rename(columns={"tag": "tags"})
    )

    merged = movies_df.merge(tag_text, on="movieId", how="left")
    merged["tags"] = merged["tags"].fillna("")
    merged["text"] = (merged["text"] + " " + merged["tags"]).str.strip()
    return merged


def train_model(
    movies_path: Path,
    ratings_path: Path,
    output_path: Path,
    max_features: int,
    min_df: int,
    tags_path: Path | None = None,
) -> None:
    movies_df = pd.read_csv(movies_path)
    ratings_df = pd.read_csv(ratings_path)

    movies_df = _build_metadata(movies_df)
    movies_df = _add_rating_stats(movies_df, ratings_df)
    if tags_path is not None:
        tags_df = pd.read_csv(tags_path)
        movies_df = _add_tags(movies_df, tags_df)

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=max_features,
        min_df=min_df,
    )
    tfidf_matrix = vectorizer.fit_transform(movies_df["text"])

    model = {
        "vectorizer": vectorizer,
        "tfidf_matrix": tfidf_matrix,
        "movies": movies_df[
            ["movieId", "title", "genres", "overview", "rating_count", "rating_mean"]
        ].reset_index(drop=True),
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "source_files": {
            "movies": str(movies_path),
            "ratings": str(ratings_path),
            "tags": str(tags_path) if tags_path is not None else None,
        },
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_path)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Train a content-based movie recommender.")
    parser.add_argument("--movies", type=Path, default=Path("data/movies.csv"))
    parser.add_argument("--ratings", type=Path, default=Path("data/ratings.csv"))
    parser.add_argument("--tags", type=Path, default=Path("data/tags.csv"))
    parser.add_argument("--output", type=Path, default=Path("ml/model.pkl"))
    parser.add_argument("--max-features", type=int, default=50_000)
    parser.add_argument("--min-df", type=int, default=2)
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()

    if not args.movies.exists():
        raise FileNotFoundError(f"Missing movies file at {args.movies}")
    if not args.ratings.exists():
        raise FileNotFoundError(f"Missing ratings file at {args.ratings}")
    tags_path = args.tags if args.tags.exists() else None

    train_model(
        movies_path=args.movies,
        ratings_path=args.ratings,
        tags_path=tags_path,
        output_path=args.output,
        max_features=args.max_features,
        min_df=args.min_df,
    )


if __name__ == "__main__":
    main()
