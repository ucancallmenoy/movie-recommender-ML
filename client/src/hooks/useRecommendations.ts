import { useCallback, useState } from "react";
import { fetchRecommendations } from "../services/recommendations";
import { Recommendation } from "../types/recommendation";

interface UseRecommendationsState {
  results: Recommendation[];
  loading: boolean;
  error: string;
  lastQuery: string;
}

export function useRecommendations() {
  const [state, setState] = useState<UseRecommendationsState>({
    results: [],
    loading: false,
    error: "",
    lastQuery: "",
  });

  const search = useCallback(async (title: string, n: number) => {
    const query = title.trim();
    if (!query) {
      setState((prev) => ({ ...prev, error: "Please enter a movie title." }));
      return;
    }

    setState((prev) => ({ ...prev, loading: true, error: "" }));
    try {
      const response = await fetchRecommendations(query, n);
      setState({
        results: response.results,
        loading: false,
        error: "",
        lastQuery: response.query,
      });
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unexpected error";
      setState({
        results: [],
        loading: false,
        error: message,
        lastQuery: "",
      });
    }
  }, []);

  return { ...state, search };
}
