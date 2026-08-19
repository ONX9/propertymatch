import { useState } from "react";
import type { FormEvent } from "react";
import "./App.css";

type Property = {
  id: number;
  title: string;
  location: string;
  property_type: string;
  bedrooms: number;
  bathrooms: number;
  price: number;
  description: string;
};

type Inquiry = {
  buyer_name: string;
  buyer_email: string;
  buyer_phone: string;
  message: string;
};

const API_BASE_URL = import.meta.env.VITE_API_URL ?? "/api";

function App() {
  const [message, setMessage] = useState("");
  const [properties, setProperties] = useState<Property[]>([]);
  const [searched, setSearched] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selectedProperty, setSelectedProperty] = useState<Property | null>(null);
  const [inquiry, setInquiry] = useState<Inquiry>({
    buyer_name: "",
    buyer_email: "",
    buyer_phone: "",
    message: "",
  });
  const [submittingInquiry, setSubmittingInquiry] = useState(false);
  const [inquiryStatus, setInquiryStatus] = useState("");

  async function searchProperties(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const query = message.trim();
    if (!query || loading) return;

    setLoading(true);
    setError("");
    setSearched(false);

    try {
      const response = await fetch(`${API_BASE_URL}/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: query }),
      });

      if (!response.ok) {
        throw new Error(`The API returned ${response.status}.`);
      }

      const data: { properties?: Property[] } = await response.json();
      setProperties(data.properties ?? []);
      setSearched(true);
    } catch (caughtError) {
      console.error("Property search failed:", caughtError);
      setError("Search service is unavailable. Start the backend on port 8000 and try again.");
    } finally {
      setLoading(false);
    }
  }

  async function submitInquiry(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedProperty || submittingInquiry) return;

    setSubmittingInquiry(true);
    setInquiryStatus("");

    try {
      const response = await fetch(`${API_BASE_URL}/inquiries`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ property_id: selectedProperty.id, ...inquiry }),
      });
      const data: { message?: string; detail?: string } = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Unable to submit your interest.");
      setInquiryStatus(data.message ?? "Your interest has been sent to the seller.");
    } catch (caughtError) {
      setInquiryStatus(caughtError instanceof Error ? caughtError.message : "Unable to submit your interest.");
    } finally {
      setSubmittingInquiry(false);
    }
  }

  return (
    <main className="app">
      <section className="hero">
        <p className="brand">PropertyMatch</p>
        <h1>Find a property that fits you.</h1>
        <p className="subtitle">Describe the home you want, including location, bedrooms, and budget.</p>

        <form className="search-box" onSubmit={searchProperties}>
          <label htmlFor="property-query">What are you looking for?</label>
          <textarea
            id="property-query"
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="e.g. I need a 3 bedroom apartment in Lekki around ₦45 million"
            rows={4}
            disabled={loading}
          />
          <button type="submit" disabled={!message.trim() || loading}>
            {loading ? "Finding properties…" : "Find properties"}
          </button>
        </form>

        {error && <p className="error" role="alert">{error}</p>}

        {searched && !error && properties.length === 0 && (
          <p className="empty">No listings matched that search. Try a different location, bedroom count, or higher budget.</p>
        )}

        {properties.length > 0 && (
          <section className="results" aria-live="polite">
            <h2>{properties.length} matching {properties.length === 1 ? "property" : "properties"}</h2>
            <div className="property-list">
              {properties.map((property) => (
                <article className="property-card" key={property.id}>
                  <div>
                    <p className="property-type">{property.property_type}</p>
                    <h3>{property.title}</h3>
                    <p>{property.location} · {property.bedrooms} bedrooms · {property.bathrooms} bathrooms</p>
                    <p>{property.description}</p>
                  </div>
                  <div className="card-actions">
                    <strong>₦{property.price.toLocaleString()}</strong>
                    <button
                      className="interest-button"
                      type="button"
                      onClick={() => {
                        setSelectedProperty(property);
                        setInquiryStatus("");
                      }}
                    >
                      I’m interested
                    </button>
                  </div>
                </article>
              ))}
            </div>

            {selectedProperty && (
              <section className="inquiry-panel">
                <h2>Contact the seller</h2>
                <p>Tell the seller you’re interested in <strong>{selectedProperty.title}</strong>.</p>
                <form className="inquiry-form" onSubmit={submitInquiry}>
                  <label htmlFor="buyer-name">Your name</label>
                  <input
                    id="buyer-name"
                    required
                    value={inquiry.buyer_name}
                    onChange={(event) => setInquiry({ ...inquiry, buyer_name: event.target.value })}
                  />
                  <label htmlFor="buyer-email">Your email</label>
                  <input
                    id="buyer-email"
                    type="email"
                    required
                    value={inquiry.buyer_email}
                    onChange={(event) => setInquiry({ ...inquiry, buyer_email: event.target.value })}
                  />
                  <label htmlFor="buyer-phone">Phone number (optional)</label>
                  <input
                    id="buyer-phone"
                    type="tel"
                    value={inquiry.buyer_phone}
                    onChange={(event) => setInquiry({ ...inquiry, buyer_phone: event.target.value })}
                  />
                  <label htmlFor="buyer-message">Message (optional)</label>
                  <textarea
                    id="buyer-message"
                    rows={3}
                    value={inquiry.message}
                    onChange={(event) => setInquiry({ ...inquiry, message: event.target.value })}
                    placeholder="I’d like to arrange a viewing."
                  />
                  <button type="submit" disabled={submittingInquiry}>
                    {submittingInquiry ? "Sending…" : "Alert seller"}
                  </button>
                </form>
                {inquiryStatus && <p className="inquiry-status" role="status">{inquiryStatus}</p>}
              </section>
            )}
          </section>
        )}
      </section>
    </main>
  );
}

export default App;
