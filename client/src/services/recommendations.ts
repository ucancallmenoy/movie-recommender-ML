import { RecommendResponse } from "../types/recommendation";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.toString() ?? "http://localhost:8000";

export async function fetchRecommendations(
  title: string,
  n: number
): Promise<RecommendResponse> {
  if (!title) {
    throw new Error("Please enter a movie title.");
  }

  const params = new URLSearchParams({ title, n: String(n) });
  const response = await fetch(`${API_BASE_URL}/recommend?${params.toString()}`);

  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    const detail =
      payload && typeof payload.detail === "string"
        ? payload.detail
        : "Request failed.";
    throw new Error(detail);
  }

  return response.json();
}
