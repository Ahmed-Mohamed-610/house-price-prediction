export type Furnishing = "Furnished" | "Semi-Furnished" | "Unfurnished";
export type Transaction = "New Property" | "Resale";
export type Ownership = "Freehold" | "Leasehold" | "Co-operative Society";
export type Status = "Ready to Move" | "Under Construction";

export interface PredictionRequest {
  location: string;
  carpet_area_sqft: number;
  floor_num: number;
  bathroom: number;
  balcony: number;
  car_parking: number;
  furnishing: Furnishing;
  transaction: Transaction;
  ownership: Ownership;
  facing?: string;
  overlooking?: string;
  status: Status;
}

export interface PredictionResponse {
  predicted_price: number;
  currency: "INR";
  model_name: string;
  data_source: string;
  area_range_sqft: number[];
  warnings: string[];
  test_mae_inr: number;
  test_rows: number;
  model_sha256: string;
}

export type NumericField = 'carpet_area_sqft'|'floor_num'|'bathroom'|'balcony'|'car_parking';
export type CategoryField = 'furnishing'|'transaction'|'ownership'|'status'|'facing'|'overlooking';
export type FormState = Record<NumericField | CategoryField | 'location', string>;

export interface ModelMetadata {
 data_source: string; model_name: string; usable_rows: number; test_rows: number;
 schema_version: 1; model_sha256: string; locations: string[]; numeric_ranges: Record<NumericField,[number,number]>; categories: Record<CategoryField,string[]>;
 area_range_sqft: [number,number]; test_metrics: {mae_inr:number;rmse_inr:number;r2:number};
 test_median_baseline:{mae_inr:number}; evaluation_limit:string;
}
