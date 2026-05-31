import { useCallback, useEffect, useState } from "react";
import { agentChat, fetchListings, Listing, semanticSearch } from "./api";

function scoreClass(score: number | null | undefined): string {
  if (score == null) return "score";
  if (score >= 70) return "score high";
  if (score >= 50) return "score mid";
  return "score low";
}

function ListingCard({ item }: { item: Listing }) {
  const inv = item.latest_analysis?.investment_score;
  const cond = item.latest_analysis?.condition_score;
  return (
    <article className="card">
      <h3>
        <a href={item.url} target="_blank" rel="noreferrer" style={{ color: "#93c5fd" }}>
          {item.title}
        </a>
      </h3>
      <p style={{ margin: "0.25rem 0", color: "#94a3b8" }}>
        {item.city || "—"} · {item.price ? `${item.price} ${item.currency || ""}` : "Price N/A"}
        {item.area_sqm ? ` · ${item.area_sqm} m²` : ""}
      </p>
      <div style={{ display: "flex", gap: "1.5rem", marginTop: "0.5rem" }}>
        <span className={scoreClass(inv)}>Investment: {inv ?? "—"}</span>
        <span className={scoreClass(cond)}>Condition: {cond ?? "—"}</span>
        <span style={{ color: "#64748b" }}>{item.analysis_status}</span>
      </div>
      {item.latest_analysis?.summary && (
        <p style={{ fontSize: "0.9rem", marginTop: "0.75rem" }}>{item.latest_analysis.summary}</p>
      )}
    </article>
  );
}

export default function App() {
  const [listings, setListings] = useState<Listing[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [city, setCity] = useState("");
  const [minScore, setMinScore] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [agentQuery, setAgentQuery] = useState("");
  const [agentReply, setAgentReply] = useState<string | null>(null);
  const [mode, setMode] = useState<"list" | "semantic" | "agent">("list");

  const loadListings = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params: Record<string, string> = { page: "1", page_size: "20" };
      if (city) params.city = city;
      if (minScore) params.min_investment_score = minScore;
      const data = await fetchListings(params);
      setListings(data.items);
      setTotal(data.total);
      setMode("list");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load");
    } finally {
      setLoading(false);
    }
  }, [city, minScore]);

  const runSemanticSearch = async () => {
    if (!searchQuery.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const data = await semanticSearch(searchQuery, city || undefined);
      setListings(data.results.map((r) => r.listing));
      setTotal(data.results.length);
      setMode("semantic");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Search failed");
    } finally {
      setLoading(false);
    }
  };

  const runAgent = async () => {
    if (!agentQuery.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const data = await agentChat(agentQuery);
      setAgentReply(data.reply);
      setListings(data.listings);
      setTotal(data.listings.length);
      setMode("agent");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Agent failed");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadListings();
  }, []);

  return (
    <div style={{ maxWidth: 960, margin: "0 auto", padding: "1.5rem" }}>
      <header style={{ marginBottom: "1.5rem" }}>
        <h1 style={{ margin: 0 }}>RE Platform</h1>
        <p style={{ color: "#64748b", margin: "0.25rem 0 0" }}>
          Investment intelligence dashboard · {total} listings
        </p>
      </header>

      <section className="card" style={{ marginBottom: "1rem" }}>
        <h2 style={{ marginTop: 0, fontSize: "1rem" }}>Filters</h2>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem", alignItems: "end" }}>
          <label>
            City
            <input value={city} onChange={(e) => setCity(e.target.value)} placeholder="Kyiv" style={{ display: "block", marginTop: 4, padding: 8, borderRadius: 6, border: "1px solid #334155", background: "#0f1419", color: "#e8eaed" }} />
          </label>
          <label>
            Min investment score
            <input value={minScore} onChange={(e) => setMinScore(e.target.value)} type="number" min={0} max={100} style={{ display: "block", marginTop: 4, padding: 8, borderRadius: 6, border: "1px solid #334155", background: "#0f1419", color: "#e8eaed", width: 120 }} />
          </label>
          <button type="button" onClick={loadListings}>Apply filters</button>
        </div>
      </section>

      <section className="card" style={{ marginBottom: "1rem" }}>
        <h2 style={{ marginTop: 0, fontSize: "1rem" }}>Semantic search</h2>
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <input value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} placeholder="renovated apartment near metro" style={{ flex: 1, padding: 8, borderRadius: 6, border: "1px solid #334155", background: "#0f1419", color: "#e8eaed" }} />
          <button type="button" onClick={runSemanticSearch}>Search</button>
        </div>
      </section>

      <section className="card" style={{ marginBottom: "1.5rem" }}>
        <h2 style={{ marginTop: 0, fontSize: "1rem" }}>AI Agent</h2>
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <input value={agentQuery} onChange={(e) => setAgentQuery(e.target.value)} placeholder="Find cheap apartments in Lviv under 80000" style={{ flex: 1, padding: 8, borderRadius: 6, border: "1px solid #334155", background: "#0f1419", color: "#e8eaed" }} />
          <button type="button" onClick={runAgent}>Ask</button>
        </div>
        {agentReply && mode === "agent" && (
          <p style={{ marginTop: "1rem", whiteSpace: "pre-wrap", fontSize: "0.95rem" }}>{agentReply}</p>
        )}
      </section>

      {loading && <p>Loading…</p>}
      {error && <p style={{ color: "#f87171" }}>{error}</p>}

      <div style={{ display: "grid", gap: "1rem" }}>
        {listings.map((item) => (
          <ListingCard key={item.id} item={item} />
        ))}
        {!loading && listings.length === 0 && (
          <p style={{ color: "#64748b" }}>No listings. Run ingestion via POST /api/v1/admin/ingest</p>
        )}
      </div>
    </div>
  );
}
