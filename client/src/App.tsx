import { useMemo, useState } from "react";
import { useRecommendations } from "./hooks/useRecommendations";

const DEFAULT_LIMIT = 10;

export default function App() {
  const [title, setTitle] = useState("");
  const [limit, setLimit] = useState(DEFAULT_LIMIT);
  const { results, loading, error, search } = useRecommendations();

  const stats = useMemo(() => {
    if (results.length === 0) {
      return "";
    }
    const top = results[0];
    return `Top match: ${top.title} (${top.similarity.toFixed(2)})`;
  }, [results]);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    await search(title, limit);
  };

  return (
    <div className="page">
      <header className="hero">
        <p className="eyebrow">Content-based recommender</p>
        <h1>Find movies that feel like the one you love.</h1>
        <p className="subhead">
          Powered by TF-IDF on genres and overview metadata, tuned for
          explainable similarity.
        </p>
      </header>

      <section className="panel">
        <form className="search" onSubmit={handleSubmit}>
          <label htmlFor="title">Movie title</label>
          <div className="search-row">
            <input
              id="title"
              type="text"
              placeholder="Try: Toy Story (1995)"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              required
            />
            <button type="submit" disabled={loading}>
              {loading ? "Searching..." : "Recommend"}
            </button>
          </div>
          <label htmlFor="limit">Number of results</label>
          <input
            id="limit"
            type="number"
            min={1}
            max={50}
            value={limit}
            onChange={(event) => setLimit(Number(event.target.value))}
          />
        </form>

        {error ? <div className="error">{error}</div> : null}
        {stats ? <div className="stats">{stats}</div> : null}

        <div className="results">
          {results.map((item) => (
            <article key={`${item.movieId}-${item.title}`} className="card">
              <div>
                <h3>{item.title}</h3>
                <p className="genres">{item.genres || "Genres unknown"}</p>
              </div>
              <div className="meta">
                <span>Similarity</span>
                <strong>{item.similarity.toFixed(3)}</strong>
                <span>Ratings</span>
                <strong>{item.rating_count}</strong>
                <span>Avg score</span>
                <strong>{item.rating_mean.toFixed(2)}</strong>
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
