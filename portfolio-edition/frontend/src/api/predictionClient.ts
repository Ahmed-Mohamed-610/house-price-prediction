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
export function predictPrice(payload:PredictionRequest){return request<PredictionResponse>('/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});}
export function getMetadata(){return request<ModelMetadata>('/metadata');}
