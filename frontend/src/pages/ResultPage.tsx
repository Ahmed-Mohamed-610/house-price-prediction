import { useLocation, useNavigate } from "react-router-dom";

function formatInr(amount: number): string {
  if (amount >= 1e7) return `₹ ${(amount / 1e7).toFixed(2)} Cr`;
  if (amount >= 1e5) return `₹ ${(amount / 1e5).toFixed(2)} Lac`;
  return `₹ ${amount.toLocaleString("en-IN")}`;
}

export default function ResultPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const state = location.state as { predictedPrice?: number; form?: { location?: string } } | null;

  if (!state?.predictedPrice) {
    return (
      <div className="panel not-found">
        <p>No estimate to show yet.</p>
        <button className="ghost" onClick={() => navigate("/")}>
          Go estimate a price
        </button>
      </div>
    );
  }

  return (
    <div className="panel result-card">
      <div className="result-label">Estimated price</div>
      <p className="result-price">{formatInr(state.predictedPrice)}</p>
      {state.form?.location && <p className="result-meta">for a property in {state.form.location}</p>}
      <div className="submit-row" style={{ justifyContent: "center", marginTop: 28 }}>
        <button className="primary" onClick={() => navigate("/")}>
          Estimate another property
        </button>
      </div>
    </div>
  );
}
