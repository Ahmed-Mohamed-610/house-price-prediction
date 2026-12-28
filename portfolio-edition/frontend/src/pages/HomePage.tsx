import {useEffect,useState} from 'react';
import PredictionForm from '../components/PredictionForm';
import {getMetadata} from '../api/predictionClient';
import type {ModelMetadata} from '../types/prediction';
function lakh(v:number){return `₹${(v/100000).toFixed(1)}L`;}
export default function HomePage(){
 const [data,setData]=useState<ModelMetadata|null>(null); const [error,setError]=useState(false);
 const [attempt,setAttempt]=useState(0);
 useEffect(()=>{
  let active=true;setError(false);setData(null);
  getMetadata().then(m=>{if(active)setData(m);}).catch(()=>{if(active)setError(true);});
  return ()=>{active=false;};
 },[attempt]);
 const load=()=>setAttempt(n=>n+1);
 return <><div className="hero"><div><span className="eyebrow">PROPERTY INTELLIGENCE / ML LAB</span><h1 className="page-title">Explore a property estimate.</h1><p className="page-subtitle">A reproducible scikit-learn experiment with a live FastAPI prediction endpoint and an accessible React interface.</p></div><span className="badge">{data?'Model connected':error?'Backend offline':'Connecting…'}</span></div>
 <div className="disclaimer"><strong>DEMONSTRATION ONLY</strong><span>{data?.data_source==='real'?'The active model uses a supplied CSV. This random-split experiment is not a certified valuation.':'The bundled model uses synthetic examples. It is not a real-estate valuation or market estimate.'}</span></div>
 <div className="workbench"><div>{data?<PredictionForm metadata={data}/>:<section className="panel" aria-live="polite"><h2>Configure a scenario</h2><p className="muted">The form becomes available after the backend provides its trained input catalog.</p></section>}</div><aside className="model-panel panel"><div className="eyebrow">MODEL CARD</div><h2>{data?.model_name || 'Housing model'}</h2><p className="muted">Train and validate candidates, then evaluate the selected pipeline on a held-out test split.</p>{data?<><div className="metric-row"><div><span>Usable records</span><strong>{data.usable_rows.toLocaleString()}</strong></div><div><span>Final test set</span><strong>{data.test_rows.toLocaleString()}</strong></div></div><div className="metric-row"><div><span>Test MAE</span><strong>{lakh(data.test_metrics.mae_inr)}</strong></div><div><span>Test R²</span><strong>{data.test_metrics.r2.toFixed(2)}</strong></div></div><div className="comparison"><p>Mean absolute error on held-out test (lower is better)</p><label>Selected model <b>{lakh(data.test_metrics.mae_inr)}</b></label><div className="track"><i style={{width:`${Math.min(100,data.test_metrics.mae_inr/Math.max(1,data.test_median_baseline.mae_inr,data.test_metrics.mae_inr)*100)}%`}}/></div><label>Median baseline <b>{lakh(data.test_median_baseline.mae_inr)}</b></label><div className="track baseline"><i style={{width:`${Math.min(100,data.test_median_baseline.mae_inr/Math.max(1,data.test_median_baseline.mae_inr,data.test_metrics.mae_inr)*100)}%`}}/></div></div><p className="limit">{data.evaluation_limit}. The observed error is substantial and must not be interpreted as a guaranteed prediction interval.</p><p className="muted">Area support: {Math.ceil(data.area_range_sqft[0])}–{Math.floor(data.area_range_sqft[1])} sqft.</p></>:error?<><p role="alert" className="limit">Model metadata unavailable. Start the backend on port 8000.</p><button className="ghost" onClick={load}>Retry connection</button></>:<p role="status">Loading test statistics…</p>}</aside></div></>;
}
