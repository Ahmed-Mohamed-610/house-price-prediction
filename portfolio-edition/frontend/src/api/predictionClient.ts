import type {PredictionRequest,PredictionResponse,ModelMetadata} from '../types/prediction';
const base=(import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/$/,'');
export class ApiError extends Error {}
async function request<T>(endpoint:string,options:RequestInit={}):Promise<T>{
 const controller=new AbortController(),timer=window.setTimeout(()=>controller.abort(),12000);
 try{
   const response=await fetch(base+endpoint,{...options,signal:controller.signal});
   const data=await response.json().catch(()=>null);
   if(!response.ok){const detail=data?.detail;const msg=Array.isArray(detail)?detail.map((x:{msg:string})=>x.msg).join('; '):typeof detail==='string'?detail:`Request failed (${response.status})`;throw new ApiError(msg);}
   if(data===null)throw new ApiError('Unexpected server response.');
   return data as T;
 }catch(error){if(error instanceof ApiError)throw error;throw new ApiError('The local prediction server is unavailable. Start the backend, then retry.');}
 finally{clearTimeout(timer);}
}
// Treat a bad or stale API payload as an error, not a result or a connected model.
const finite=(v:unknown):v is number=>typeof v==='number' && Number.isFinite(v);
const positive=(v:unknown):v is number=>finite(v) && v>0;
const digest=(v:unknown):v is string=>typeof v==='string' && /^[a-f0-9]{64}$/.test(v);
const stringList=(x:unknown):x is string[]=>Array.isArray(x)&&x.every(v=>typeof v==='string');
const range=(x:unknown)=>Array.isArray(x)&&x.length===2&&finite(x[0])&&finite(x[1])&&x[0]<=x[1];
const numbers=['carpet_area_sqft','floor_num','bathroom','balcony','car_parking'] as const;
const categories=['furnishing','transaction','ownership','facing','overlooking','status'] as const;
export async function predictPrice(payload:PredictionRequest,modelHash:string){
 const r=await request<PredictionResponse>('/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
 if(!r || !positive(r.predicted_price) || r.currency!=='INR' || !stringList(r.warnings)
 || !finite(r.test_mae_inr) || r.test_mae_inr<0 || !positive(r.test_rows) || !digest(r.model_sha256)
 || typeof r.model_name!=='string' || !['synthetic','real'].includes(r.data_source))
   throw new ApiError('The prediction server returned an invalid result.');
 if(r.model_sha256!==modelHash)throw new ApiError('The active model changed. Reload this page to use its new input catalog.');
 return r;
}
export async function getMetadata(){
 const m=await request<ModelMetadata>('/metadata');
 if(!m || m.schema_version!==1 || !digest(m.model_sha256) || typeof m.model_name!=='string'
 || !['synthetic','real'].includes(m.data_source) || typeof m.evaluation_limit!=='string'
 || !positive(m.usable_rows) || !positive(m.test_rows) || !stringList(m.locations)||!m.locations.length
 || !range(m.area_range_sqft)||!m.numeric_ranges||!numbers.every(k=>range(m.numeric_ranges[k]))
 || !m.categories||!categories.every(k=>stringList(m.categories[k]))
 || !m.test_metrics||!finite(m.test_metrics.mae_inr)||m.test_metrics.mae_inr<0
 || !finite(m.test_metrics.r2)||!finite(m.test_median_baseline?.mae_inr)||m.test_median_baseline.mae_inr<0)
   throw new ApiError('The local model metadata is missing or incompatible. Re-run training.');
 return m;
}
