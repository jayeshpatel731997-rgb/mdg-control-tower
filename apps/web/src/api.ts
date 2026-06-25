export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export type WorkflowStatus = "open" | "assigned" | "in_review" | "approved" | "rejected" | "resolved";

export type ValidationException = {
  id: number;
  severity: "critical" | "high" | "medium" | "low" | string;
  domain: string;
  record_key: string;
  field: string | null;
  rule_code: string;
  rule_name: string;
  message: string;
  business_impact: string;
  owner: string | null;
  status: WorkflowStatus;
  created_at: string;
  updated_at: string;
  resolved_at: string | null;
};

export type RuleCatalogItem = {
  code: string;
  name: string;
  domain: string;
  severity: string;
  description: string;
  business_impact: string;
};

export type HealthKpis = {
  total_exceptions: number;
  open_exceptions: number;
  critical_exceptions: number;
  by_severity: Record<string, number>;
  by_domain: Record<string, number>;
  rule_count: number;
};

export type Material = {
  id: number;
  material_number: string | null;
  description: string | null;
  material_type: string | null;
  base_uom: string | null;
  status: string;
  planner_owner: string | null;
  safety_stock: number | null;
};

export type Supplier = {
  id: number;
  supplier_number: string | null;
  name: string | null;
  country: string | null;
  status: string;
  quality_rating: number | null;
};

export type Plant = {
  id: number;
  plant_code: string | null;
  name: string | null;
  region: string | null;
  status: string;
};

export type SupplierMaterial = {
  id: number;
  material_number: string | null;
  supplier_number: string | null;
  plant_code: string | null;
  approved_source: boolean;
  lead_time_days: number | null;
  moq: number | null;
  lot_size: number | null;
  status: string;
  owner: string | null;
};

export type Bom = {
  id: number;
  parent_material_number: string | null;
  component_material_number: string | null;
  plant_code: string | null;
  quantity_per: number | null;
  scrap_percent: number | null;
  status: string;
};

export type ImpactDriver = {
  driver: string;
  rule_code: string;
  exceptions: number;
  impact: string;
};

export type ImpactSummary = {
  inventory_distortion_percent: number;
  service_risk_exposure_percent: number;
  planning_volatility_index: number;
  impacted_materials: number;
  estimated_excess_inventory_units: number;
  estimated_stockout_risk_units: number;
  drivers: ImpactDriver[];
  generated_at: string;
};

export type AppData = {
  health: HealthKpis;
  exceptions: ValidationException[];
  rules: RuleCatalogItem[];
  materials: Material[];
  suppliers: Supplier[];
  plants: Plant[];
  supplierMaterials: SupplierMaterial[];
  boms: Bom[];
  impact: ImpactSummary;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`${response.status} ${response.statusText}: ${detail}`);
  }
  return response.json() as Promise<T>;
}

export async function loadAppData(): Promise<AppData> {
  const [health, exceptions, rules, materials, suppliers, plants, supplierMaterials, boms, impact] =
    await Promise.all([
      request<HealthKpis>("/kpis/data-quality-health"),
      request<ValidationException[]>("/exceptions"),
      request<RuleCatalogItem[]>("/rules"),
      request<Material[]>("/materials"),
      request<Supplier[]>("/suppliers"),
      request<Plant[]>("/plants"),
      request<SupplierMaterial[]>("/supplier-materials"),
      request<Bom[]>("/boms"),
      request<ImpactSummary>("/impact-simulator/summary"),
    ]);

  return { health, exceptions, rules, materials, suppliers, plants, supplierMaterials, boms, impact };
}

export function healthCheck(): Promise<{ status: string; service: string }> {
  return request("/health");
}

export function seedDirtyData(): Promise<unknown> {
  return request("/seed?dirty=true&reset=true", { method: "POST" });
}

export function runValidation(): Promise<unknown> {
  return request("/validation/run", { method: "POST" });
}

export function updateExceptionStatus(
  id: number,
  status: WorkflowStatus,
  owner?: string | null,
): Promise<ValidationException> {
  return request(`/exceptions/${id}/status`, {
    method: "PATCH",
    body: JSON.stringify({ status, owner }),
  });
}

export function exportUrl(domain: "materials" | "suppliers" | "boms" | "source-lists"): string {
  return `${API_BASE_URL}/exports/golden-master/${domain}.csv`;
}

