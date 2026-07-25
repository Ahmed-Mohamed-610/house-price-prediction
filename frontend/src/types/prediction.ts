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
}
