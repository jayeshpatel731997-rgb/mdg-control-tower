import type { AppData, ValidationException } from "./api";

export type Kpi = {
  label: string;
  value: string;
  detail: string;
  tone: "good" | "warn" | "bad" | "neutral";
};

export type DomainHealth = {
  domain: string;
  records: number;
  exceptions: number;
  score: number;
};

export function buildKpis(data: AppData): Kpi[] {
  const openExceptions = data.exceptions.filter((item) => item.status !== "resolved");
  const highSeverity = data.exceptions.filter((item) => ["critical", "high"].includes(item.severity)).length;
  const duplicateFailures = data.exceptions.filter((item) => item.rule_code.includes("DUP")).length;
  const duplicateBase = Math.max(data.materials.length + data.suppliers.length, 1);
  const referentialFailures = data.exceptions.filter((item) => item.rule_code.includes("REF")).length;
  const agedOpen = openExceptions.filter((item) => ageDays(item.created_at) >= 7).length;
  const mediumSeverity = data.exceptions.filter((item) => item.severity === "medium").length;
  const score = Math.max(
    0,
    Math.round(
      100 -
        data.health.critical_exceptions * 4 -
        (highSeverity - data.health.critical_exceptions) * 1.2 -
        mediumSeverity * 0.5,
    ),
  );

  return [
    {
      label: "Overall data-quality score",
      value: `${score}`,
      detail: "Calculated from open and high-impact exception load",
      tone: score >= 85 ? "good" : score >= 70 ? "warn" : "bad",
    },
    {
      label: "Open exceptions",
      value: `${openExceptions.length}`,
      detail: "Unresolved validation failures in steward workflow",
      tone: openExceptions.length ? "warn" : "good",
    },
    {
      label: "High-severity exceptions",
      value: `${highSeverity}`,
      detail: "Critical and high failures affecting planning reliability",
      tone: highSeverity ? "bad" : "good",
    },
    {
      label: "Duplicate rate",
      value: `${((duplicateFailures / duplicateBase) * 100).toFixed(1)}%`,
      detail: "Duplicate material and supplier identifiers",
      tone: duplicateFailures ? "warn" : "good",
    },
    {
      label: "Referential-integrity failures",
      value: `${referentialFailures}`,
      detail: "Broken material, supplier, plant, or BOM links",
      tone: referentialFailures ? "bad" : "good",
    },
    {
      label: "Simulated inventory distortion",
      value: `${data.impact.inventory_distortion_percent.toFixed(1)}%`,
      detail: "Estimated inventory signal distortion from dirty master data",
      tone: data.impact.inventory_distortion_percent > 25 ? "bad" : "warn",
    },
    {
      label: "Simulated service-risk exposure",
      value: `${data.impact.service_risk_exposure_percent.toFixed(1)}%`,
      detail: "Estimated shortage and escalation exposure",
      tone: data.impact.service_risk_exposure_percent > 25 ? "bad" : "warn",
    },
    {
      label: "Exception SLA aging",
      value: `${agedOpen}`,
      detail: "Open exceptions older than seven days",
      tone: agedOpen ? "bad" : "good",
    },
  ];
}

export function buildDomainHealth(data: AppData): DomainHealth[] {
  const recordCounts: Record<string, number> = {
    materials: data.materials.length,
    suppliers: data.suppliers.length,
    plants: data.plants.length,
    supplier_materials: data.supplierMaterials.length,
    boms: data.boms.length,
  };

  return Object.entries(recordCounts).map(([domain, records]) => {
    const exceptions = data.exceptions.filter((item) => item.domain === domain).length;
    const score = Math.max(0, Math.round(100 - (exceptions / Math.max(records, 1)) * 18));
    return { domain, records, exceptions, score };
  });
}

export function severityRank(exception: ValidationException): number {
  const rank: Record<string, number> = { critical: 0, high: 1, medium: 2, low: 3 };
  return rank[exception.severity] ?? 4;
}

export function ageDays(isoDate: string): number {
  const created = new Date(isoDate).getTime();
  const now = Date.now();
  return Math.max(0, Math.floor((now - created) / 86_400_000));
}

export function formatDomain(domain: string): string {
  return domain.replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());
}
