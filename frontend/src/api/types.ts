export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  date_joined: string;
}

export interface Tokens {
  access: string;
  refresh: string;
}

export interface Page<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface Category {
  id: number;
  name: string;
  category_type: "income" | "expense" | "transfer";
  color: string;
  icon: string;
  parent: number | null;
  is_active: boolean;
}

export interface Asset {
  id: number;
  name: string;
  asset_type: string;
  currency: string;
  opening_balance: string;
  balance: string;
  notes: string;
  is_active: boolean;
}

export interface Income {
  id: number;
  category: number;
  category_name: string;
  asset: number;
  asset_name: string;
  amount: string;
  source: string;
  date: string;
  note: string;
}

export interface Expense {
  id: number;
  category: number;
  category_name: string;
  asset: number;
  asset_name: string;
  amount: string;
  date: string;
  note: string;
}

export interface Transfer {
  id: number;
  from_asset: number;
  from_asset_name: string;
  to_asset: number;
  to_asset_name: string;
  amount: string;
  fee: string;
  date: string;
  note: string;
}

export interface DashboardSummary {
  total_balance: string;
  month_income: string;
  month_expense: string;
  month_transfer: string;
  month_savings: string;
  expense_by_category: { category__name: string; category__color: string; total: string }[];
  recent_income: { id: number; amount: string; source: string; date: string; category__name: string; asset__name: string }[];
  recent_expense: { id: number; amount: string; date: string; category__name: string; asset__name: string }[];
  recent_transfer: { id: number; amount: string; date: string; from_asset__name: string; to_asset__name: string }[];
  assets: { id: number; name: string; asset_type: string; currency: string; balance: string }[];
}

export interface TrendMonth {
  year: number;
  month: number;
  income: string;
  expense: string;
  savings_rate: number;
}

export interface CategoryBreakdown {
  type: string;
  start: string;
  end: string;
  grand_total: string;
  breakdown: { category__name: string; total: string; share: number }[];
}

export interface ReportMonth {
  year: number;
  month: number;
  total_income: string;
  total_expense: string;
  savings: string;
  income_by_category: { name: string; color: string; total: string }[];
  expense_by_category: { name: string; color: string; total: string }[];
}

export interface Reconciliation {
  id: number;
  asset: number;
  asset_name: string;
  expected_balance: string;
  statement_balance: string;
  difference: string;
  status: "matched" | "mismatched" | "pending";
  reconciled_at: string;
}