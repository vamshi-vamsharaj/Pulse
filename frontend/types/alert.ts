export type AlertCondition = "ABOVE" | "BELOW";
export type AlertStatus = "ACTIVE" | "TRIGGERED" | "CANCELLED";

export const SUPPORTED_ASSET_SYMBOLS = [
  "BTC",
  "ETH",
  "SOL",
  "BNB",
  "XRP",
  "ADA",
  "DOGE",
  "MATIC",
  "DOT",
  "LTC",
] as const;

export type AssetSymbol = (typeof SUPPORTED_ASSET_SYMBOLS)[number];

export interface Alert {
  id: string;
  user_id: string;
  asset_symbol: string;
  condition: AlertCondition;
  target_value: string;
  status: AlertStatus;
  created_at: string;
  updated_at: string;
}

export interface TriggerEvent {
  id: string;
  alert_id: string;
  price_at_trigger: string;
  triggered_at: string;
}

export interface AlertCreateInput {
  asset_symbol: string;
  condition: AlertCondition;
  target_value: string;
}

export interface AlertUpdateInput {
  condition?: AlertCondition;
  target_value?: string;
}

export interface AlertListParams {
  status?: AlertStatus;
  asset_symbol?: string;
  sort?: string;
  page?: number;
  page_size?: number;
}