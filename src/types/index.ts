// ── Auth ─────────────────────────────────────────────────────────────
export interface User {
  id: string;
  email: string;
  name: string;
}

export interface AuthState {
  user: User | null;
  accessToken: string | null;
}

// ── Activities ────────────────────────────────────────────────────────
export type ActivityCategory = 'flight' | 'food' | 'energy' | 'transport';

export interface Activity {
  id: string;
  category: ActivityCategory;
  details: Record<string, unknown>;
  co2_kg: number;
  logged_at: string;
}

export interface MonthlySummary {
  month: string;
  total_co2_kg: number;
  by_category: Record<ActivityCategory, number>;
}

// ── Prediction ────────────────────────────────────────────────────────
export type DietType = 'vegetarian' | 'mixed' | 'heavy_meat';
export type TransportMode = 'car' | 'bus' | 'train' | 'metro' | 'motorbike';

export interface PredictRequest {
  n_flights_year: number;
  avg_flight_distance: number;
  monthly_kwh: number;
  transport_km_week: number;
  diet_type: DietType;
  transport_mode: TransportMode;
}

export interface PredictResponse {
  predicted_annual_co2_kg: number;
}

export interface SegmentResponse {
  segment: number;
  segment_label: string;
  period: string;
  feature_vector: Record<string, number>;
}

// ── Simulator ────────────────────────────────────────────────────────
export type HaulType = 'short' | 'medium' | 'long';

export interface FlightSwapRequest {
  n_flights: number;
  distance_km: number;
  from_haul: HaulType;
  to_alternative: string;
}

export interface DietChangeRequest {
  current_food_kg: Record<string, number>;
  new_food_kg: Record<string, number>;
}

export interface EnergyReductionRequest {
  current_kwh: number;
  reduction_pct: number;
}

export interface TransportSwapRequest {
  distance_km_week: number;
  from_mode: TransportMode;
  to_mode: TransportMode;
}

export interface SimulationResult {
  current_co2_kg: number;
  new_co2_kg: number;
  saved_co2_kg: number;
  saved_pct: number;
}

// ── Advisor ──────────────────────────────────────────────────────────
export interface AdvisorRequest {
  question: string;
}
export interface AdvisorResponse {
  answer: string;
}

// ── Interview ─────────────────────────────────────────────────────────
export interface InterviewMessageRequest {
  session_id?: string;
  message: string;
}
export interface InterviewResponse {
  session_id: string;
  reply: string;
  done: boolean;
}
