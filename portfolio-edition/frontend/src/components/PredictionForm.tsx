import { FormEvent, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { predictPrice, ApiError } from "../api/predictionClient";
import type { PredictionRequest, ModelMetadata, NumericField, CategoryField, FormState } from "../types/prediction";

const FURNISHING_OPTIONS = ["Furnished", "Semi-Furnished", "Unfurnished"] as const;
const TRANSACTION_OPTIONS = ["New Property", "Resale"] as const;
const OWNERSHIP_OPTIONS = ["Freehold", "Leasehold", "Co-operative Society"] as const;
const STATUS_OPTIONS = ["Ready to Move", "Under Construction"] as const;
const FACING_OPTIONS = ["East", "West", "North", "South", "North-East", "North-West", "South-East", "South-West"];
const OVERLOOKING_OPTIONS = ["Garden/Park", "Main Road", "Pool", "Not Available"];

const allowedOptions:Record<CategoryField,readonly string[]>={
 furnishing:FURNISHING_OPTIONS,transaction:TRANSACTION_OPTIONS,ownership:OWNERSHIP_OPTIONS,
 status:STATUS_OPTIONS,facing:FACING_OPTIONS,overlooking:OVERLOOKING_OPTIONS,
};
const numericFields:NumericField[]=['carpet_area_sqft','floor_num','bathroom','balcony','car_parking'];

export default function PredictionForm({metadata}: {metadata: ModelMetadata}) {
  const navigate = useNavigate(), route=useLocation();
  const {locations,numeric_ranges:bounds}=metadata;
  const options = Object.fromEntries(Object.entries(allowedOptions).map(([key, values])=>
    [key, values.filter(value=>metadata.categories[key as CategoryField].includes(value))]
  )) as Record<CategoryField,string[]>;
  const cap=(key:NumericField,value:number)=> {
    const [low,high]=bounds[key];
    const min=key==='carpet_area_sqft'?low:Math.ceil(low);
    const max=key==='carpet_area_sqft'?high:Math.floor(high);
    return String(Math.min(max,Math.max(min,value)));
  };
  const initialState:FormState={
    location:locations.find(x=>x!=='other') ?? locations[0] ?? '',
    carpet_area_sqft:'',floor_num:'',bathroom:'',
    balcony:cap('balcony',0),car_parking:cap('car_parking',0),
    furnishing:options.furnishing[0]??'',transaction:options.transaction[0]??'',
    ownership:options.ownership[0]??'',status:options.status[0]??'',facing:'',overlooking:'',
  };
  const [form, setForm] = useState<FormState>(()=>{
    const draft=(route.state as {form?:FormState}|null)?.form;
    return draft ? {...initialState,...draft} : initialState;
  });
  const [errors, setErrors] = useState<Partial<Record<keyof FormState, string>>>({});
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  function update<K extends keyof FormState>(key: K, value: string) {
    setForm((prev) => ({ ...prev, [key]: value }));
    setErrors(prev => ({...prev,[key]: undefined}));
  }

  function validate(): boolean {
    const next: Partial<Record<keyof FormState, string>> = {};
    if (!locations.includes(form.location)) next.location = "Please choose a supported location.";
    const area=Number(form.carpet_area_sqft);
    if (!form.carpet_area_sqft.trim() || !Number.isFinite(area) || area<=0 || area>100000) next.carpet_area_sqft="Enter a valid positive area.";
    else if (area<bounds.carpet_area_sqft[0] || area>bounds.carpet_area_sqft[1]) next.carpet_area_sqft=`Area must be within ${Math.ceil(bounds.carpet_area_sqft[0])}–${Math.floor(bounds.carpet_area_sqft[1])} sqft.`;
    const counts=numericFields.filter(k=>k!=='carpet_area_sqft');
    for (const key of counts) {const n=Number(form[key]);const min=Math.ceil(bounds[key][0]),max=Math.floor(bounds[key][1]); if(!form[key].trim() || !Number.isInteger(n) || n<min || n>max)next[key]=`Enter a whole number from ${min} to ${max}.`;}
    for (const field of Object.keys(options) as CategoryField[]) if (!(form[field]==='' && ['facing','overlooking'].includes(field)) && !options[field].includes(form[field])) next[field]='Select an option supported by the active model.';
    setErrors(next);
    return Object.keys(next).length === 0;
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (loading) return;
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
      const result = await predictPrice(payload,metadata.model_sha256);
      navigate("/result", { state: { result, form } });
    } catch (err) {
      setSubmitError(err instanceof ApiError ? err.message : "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="panel" onSubmit={handleSubmit} noValidate>
      <div className="form-heading"><div><span className="eyebrow">01 / PROPERTY DETAILS</span><h2>Configure a scenario</h2></div><button type="button" className="ghost" disabled={loading} onClick={()=>{setForm({...initialState,carpet_area_sqft:cap('carpet_area_sqft',1200),floor_num:cap('floor_num',4),bathroom:cap('bathroom',2),balcony:cap('balcony',1),car_parking:cap('car_parking',1),facing:options.facing.includes('East')?'East':'',overlooking:options.overlooking.includes('Garden/Park')?'Garden/Park':''});setErrors({});setSubmitError(null);}}>Load example</button></div>
      <fieldset disabled={loading}>
      <div className="field-grid">
        <div className="field span-2">
          <label htmlFor="location">Location</label>
          <select id="location" aria-describedby={errors.location?"error-location":undefined} aria-invalid={!!errors.location} value={form.location} onChange={(e) => update("location", e.target.value)}>
            {locations.map((loc) => (
              <option key={loc} value={loc}>
                {loc === "other" ? "Other / unlisted locality" : loc}
              </option>
            ))}
          </select>
          {errors.location && <span id="error-location" className="field-error">{errors.location}</span>}
        </div>

        <div className="field">
          <label htmlFor="carpet_area_sqft">Carpet area (sqft)</label>
          <input
            id="carpet_area_sqft" aria-describedby={errors.carpet_area_sqft?"error-carpet_area_sqft":undefined}
            aria-invalid={!!errors.carpet_area_sqft}
            type="number"
            step="any"
            min={bounds.carpet_area_sqft[0]} max={bounds.carpet_area_sqft[1]}
            value={form.carpet_area_sqft}
            onChange={(e) => update("carpet_area_sqft", e.target.value)}
            placeholder="e.g. 1200"
          />
          {errors.carpet_area_sqft && <span id="error-carpet_area_sqft" className="field-error">{errors.carpet_area_sqft}</span>}
        </div>

        <div className="field">
          <label htmlFor="floor_num">Floor number</label>
          <input
            id="floor_num" aria-describedby={errors.floor_num?"error-floor_num":undefined}
            aria-invalid={!!errors.floor_num}
            type="number"
            step={1}
            min={Math.ceil(bounds.floor_num[0])} max={Math.floor(bounds.floor_num[1])}
            value={form.floor_num}
            onChange={(e) => update("floor_num", e.target.value)}
            placeholder="0 = ground"
          />
          {errors.floor_num && <span id="error-floor_num" className="field-error">{errors.floor_num}</span>}
        </div>

        <div className="field">
          <label htmlFor="bathroom">Bathrooms</label>
          <input
            id="bathroom" aria-describedby={errors.bathroom?"error-bathroom":undefined}
            aria-invalid={!!errors.bathroom}
            type="number"
            step={1}
            min={Math.ceil(bounds.bathroom[0])} max={Math.floor(bounds.bathroom[1])}
            value={form.bathroom}
            onChange={(e) => update("bathroom", e.target.value)}
          />
          {errors.bathroom && <span id="error-bathroom" className="field-error">{errors.bathroom}</span>}
        </div>

        <div className="field">
          <label htmlFor="balcony">Balconies</label>
          <input
            id="balcony" aria-describedby={errors.balcony?"error-balcony":undefined}
            aria-invalid={!!errors.balcony}
            type="number"
            step={1}
            min={Math.ceil(bounds.balcony[0])} max={Math.floor(bounds.balcony[1])}
            value={form.balcony}
            onChange={(e) => update("balcony", e.target.value)}
          />
          {errors.balcony && <span id="error-balcony" className="field-error">{errors.balcony}</span>}
        </div>

        <div className="field">
          <label htmlFor="car_parking">Car parking spots</label>
          <input
            id="car_parking" aria-describedby={errors.car_parking?"error-car_parking":undefined}
            aria-invalid={!!errors.car_parking}
            type="number"
            step={1}
            min={Math.ceil(bounds.car_parking[0])} max={Math.floor(bounds.car_parking[1])}
            value={form.car_parking}
            onChange={(e) => update("car_parking", e.target.value)}
          />
          {errors.car_parking && <span id="error-car_parking" className="field-error">{errors.car_parking}</span>}
        </div>

        <div className="field">
          <label htmlFor="furnishing">Furnishing</label>
          <select id="furnishing" aria-invalid={!!errors.furnishing} aria-describedby={errors.furnishing?"error-furnishing":undefined} value={form.furnishing} onChange={(e) => update("furnishing", e.target.value)}>
            {options.furnishing.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
          {errors.furnishing && <span id="error-furnishing" className="field-error">{errors.furnishing}</span>}
        </div>

        <div className="field">
          <label htmlFor="transaction">Transaction</label>
          <select id="transaction" aria-invalid={!!errors.transaction} aria-describedby={errors.transaction?"error-transaction":undefined} value={form.transaction} onChange={(e) => update("transaction", e.target.value)}>
            {options.transaction.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
          {errors.transaction && <span id="error-transaction" className="field-error">{errors.transaction}</span>}
        </div>

        <div className="field">
          <label htmlFor="ownership">Ownership</label>
          <select id="ownership" aria-invalid={!!errors.ownership} aria-describedby={errors.ownership?"error-ownership":undefined} value={form.ownership} onChange={(e) => update("ownership", e.target.value)}>
            {options.ownership.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
          {errors.ownership && <span id="error-ownership" className="field-error">{errors.ownership}</span>}
        </div>

        <div className="field">
          <label htmlFor="status">Status</label>
          <select id="status" aria-invalid={!!errors.status} aria-describedby={errors.status?"error-status":undefined} value={form.status} onChange={(e) => update("status", e.target.value)}>
            {options.status.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
          {errors.status && <span id="error-status" className="field-error">{errors.status}</span>}
        </div>

        <div className="field">
          <label htmlFor="facing">Facing (optional)</label>
          <select id="facing" aria-invalid={!!errors.facing} aria-describedby={errors.facing?"error-facing":undefined} value={form.facing} onChange={(e) => update("facing", e.target.value)}>
            <option value="">Not specified</option>
            {options.facing.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
          {errors.facing && <span id="error-facing" className="field-error">{errors.facing}</span>}
        </div>

        <div className="field">
          <label htmlFor="overlooking">Overlooking (optional)</label>
          <select id="overlooking" aria-invalid={!!errors.overlooking} aria-describedby={errors.overlooking?"error-overlooking":undefined} value={form.overlooking} onChange={(e) => update("overlooking", e.target.value)}>
            <option value="">Not specified</option>
            {options.overlooking.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
          {errors.overlooking && <span id="error-overlooking" className="field-error">{errors.overlooking}</span>}
        </div>
      </div></fieldset>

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

      {Object.keys(errors).some(key=>errors[key as keyof FormState]) && <p className="field-error" role="alert">Check the highlighted fields and try again.</p>}
      {submitError && <div role="alert" className="form-error-banner">{submitError}</div>}
    </form>
  );
}
