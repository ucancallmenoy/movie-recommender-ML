export interface Recommendation {
  movieId: number;
  title: string;
  genres: string;
  similarity: number;
  rating_count: number;
  rating_mean: number;
}

export interface RecommendResponse {
  query: string;
  results: Recommendation[];
}
