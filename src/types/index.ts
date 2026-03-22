export interface ImportResult {
  total_rows: number;
  imported: number;
  updated: number;
  skipped: number;
  errors: string[];
}

export interface MasterSheetRow {
  pan: string | null;
  name: string | null;
  app_code: string | null;
  email: string | null;
  mobile: string | null;
  relationship_manager: string | null;
  aum: number | string | null;
  city: string | null;
  profession: string | null;
  kyc_check: string | null;
  client_rating: string | null;
  first_investment_date: string | null;
  debt: number | string | null;
  equity: number | string | null;
  hybrid: number | string | null;
  liquid_and_ultra_short: number | string | null;
  other: number | string | null;
  arbitrage: number | string | null;
  total: number | string | null;
  allocation: number | string | null;
  client_status: "active" | "pending";
  portfolio_updated: boolean;
}

export interface PaginatedMasterSheet {
  items: MasterSheetRow[];
  page: number;
  page_size: number;
  total_count: number;
  total_pages: number;
}
