import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import locations from "../locations.json";
import { predictPrice, ApiError } from "../api/predictionClient";
import type { PredictionRequest } from "../types/prediction";

const FURNISHING_OPTIONS = ["Furnished", "Semi-Furnished", "Unfurnished"] as const;
const TRANSACTION_OPTIONS = ["New Property", "Resale"] as const;
const OWNERSHIP_OPTIONS = ["Freehold", "Leasehold", "Co-operative Society"] as const;
const STATUS_OPTIONS = ["Ready to Move", "Under Construction"] as const;
const FACING_OPTIONS = ["East", "West", "North", "South", "North-East", "North-West", "South-East", "South-West"];
const OVERLOOKING_OPTIONS = ["Garden/Park", "Main Road", "Pool", "Not Available"];

type FormState = {
  location: string;
  carpet_area_sqft: string;
  floor_num: string;
  bathroom: string;
  balcony: string;
  car_parking: string;
  furnishing: string;
  transaction: string;
  ownership: string;
  facing: string;
  overlooking: string;
  status: string;
};

const initialState: FormState = {
  location: locations[0] ?? "",
  carpet_area_sqft: "",
  floor_num: "",
  bathroom: "",
  balcony: "0",
  car_parking: "0",
  furnishing: FURNISHING_OPTIONS[0],
  transaction: TRANSACTION_OPTIONS[0],
  ownership: OWNERSHIP_OPTIONS[0],
  facing: "",
  overlooking: "",
  status: STATUS_OPTIONS[0],
};

export default function PredictionForm() {
  const navigate = useNavigate();
  const [form, setForm] = useState<FormState>(initialState);
  const [errors, setErrors] = useState<Partial<Record<keyof FormState, string>>>({});
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  function update<K extends keyof FormState>(key: K, value: string) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  function validate(): boolean {
    const next: Partial<Record<keyof FormState, string>> = {};
    if (!form.location) next.location = "Please choose a location.";
    if (!form.carpet_area_sqft || Number(form.carpet_area_sqft) <= 0)
      next.carpet_area_sqft = "Carpet area must be greater than 0.";
    if (form.floor_num === "" || Number(form.floor_num) < -1)
      next.floor_num = "Enter a valid floor number.";
    if (!form.bathroom || Number(form.bathroom) < 0)
      next.bathroom = "Enter the number of bathrooms.";
    setErrors(next);
    return Object.keys(next).length === 0;
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitError(null);
    if (!validate()) return;

    const payload: PredictionRequest = {
      location: form.location,
      carpet_area_sqft: Number(form.carpet_area_sqft),
      floor_num: Number(form.floor_num),
      bathroom: Number(form.bathroom),
      balcony: Number(form.balcony || 0),
      car_parking: Number(form.car_parking || 0),
      furnishing: form.furnishing as PredictionRequest["furnishing"],
      transaction: form.transaction as PredictionRequest["transaction"],
      ownership: form.ownership as PredictionRequest["ownership"],
      facing: form.facing || undefined,
      overlooking: form.overlooking || undefined,
      status: form.status as PredictionRequest["status"],
    };

    setLoading(true);
    try {
      const result = await predictPrice(payload);
      navigate("/result", { state: { predictedPrice: result.predicted_price, form } });
    } catch (err) {
      setSubmitError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="panel" onSubmit={handleSubmit} noValidate>
      <div className="field-grid">
        <div className="field span-2">
          <label htmlFor="location">Location</label>
          <select id="location" value={form.location} onChange={(e) => update("location", e.target.value)}>
            {locations.map((loc) => (
              <option key={loc} value={loc}>
                {loc}
              </option>
            ))}
          </select>
          {errors.location && <span className="field-error">{errors.location}</span>}
        </div>

        <div className="field">
          <label htmlFor="carpet_area_sqft">Carpet area (sqft)</label>
          <input
            id="carpet_area_sqft"
            type="number"
            min={1}
            value={form.carpet_area_sqft}
            onChange={(e) => update("carpet_area_sqft", e.target.value)}
            placeholder="e.g. 1200"
          />
          {errors.carpet_area_sqft && <span className="field-error">{errors.carpet_area_sqft}</span>}
        </div>

        <div className="field">
          <label htmlFor="floor_num">Floor number</label>
          <input
            id="floor_num"
            type="number"
            min={-1}
            value={form.floor_num}
            onChange={(e) => update("floor_num", e.target.value)}
            placeholder="0 = ground"
          />
          {errors.floor_num && <span className="field-error">{errors.floor_num}</span>}
        </div>

        <div className="field">
          <label htmlFor="bathroom">Bathrooms</label>
          <input
            id="bathroom"
            type="number"
            min={0}
            value={form.bathroom}
            onChange={(e) => update("bathroom", e.target.value)}
          />
          {errors.bathroom && <span className="field-error">{errors.bathroom}</span>}
        </div>

        <div className="field">
          <label htmlFor="balcony">Balconies</label>
          <input
            id="balcony"
            type="number"
            min={0}
            value={form.balcony}
            onChange={(e) => update("balcony", e.target.value)}
          />
        </div>

        <div className="field">
          <label htmlFor="car_parking">Car parking spots</label>
          <input
            id="car_parking"
            type="number"
            min={0}
            value={form.car_parking}
            onChange={(e) => update("car_parking", e.target.value)}
          />
        </div>

        <div className="field">
          <label htmlFor="furnishing">Furnishing</label>
          <select id="furnishing" value={form.furnishing} onChange={(e) => update("furnishing", e.target.value)}>
            {FURNISHING_OPTIONS.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="transaction">Transaction</label>
          <select id="transaction" value={form.transaction} onChange={(e) => update("transaction", e.target.value)}>
            {TRANSACTION_OPTIONS.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="ownership">Ownership</label>
          <select id="ownership" value={form.ownership} onChange={(e) => update("ownership", e.target.value)}>
            {OWNERSHIP_OPTIONS.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="status">Status</label>
          <select id="status" value={form.status} onChange={(e) => update("status", e.target.value)}>
            {STATUS_OPTIONS.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="facing">Facing (optional)</label>
          <select id="facing" value={form.facing} onChange={(e) => update("facing", e.target.value)}>
            <option value="">Not specified</option>
            {FACING_OPTIONS.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="overlooking">Overlooking (optional)</label>
          <select id="overlooking" value={form.overlooking} onChange={(e) => update("overlooking", e.target.value)}>
            <option value="">Not specified</option>
            {OVERLOOKING_OPTIONS.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="submit-row">
        <button className="primary" type="submit" disabled={loading}>
          {loading ? "Estimating…" : "Estimate price"}
        </button>
        {loading && (
          <div className="loading-row">
            <span className="spinner" />
            Talking to the model…
          </div>
        )}
      </div>

      {submitError && <div className="form-error-banner">{submitError}</div>}
    </form>
  );
}
