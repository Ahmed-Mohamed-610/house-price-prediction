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
}

export interface ModelMetadata {
 data_source: string; model_name: string; usable_rows: number; test_rows: number;
 area_range_sqft: number[]; test_metrics: {mae_inr:number;rmse_inr:number;r2:number};
 test_median_baseline:{mae_inr:number}; evaluation_limit:string;
}
