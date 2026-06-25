import {
  Activity,
  AlertTriangle,
  ArrowDownToLine,
  Boxes,
  ClipboardList,
  Database,
  FileCheck2,
  Gauge,
  GitBranch,
  RefreshCw,
  ShieldCheck,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import {
  API_BASE_URL,
  type AppData,
  type ValidationException,
  type WorkflowStatus,
  exportUrl,
  healthCheck,
  loadAppData,
  runValidation,
  seedDirtyData,
  updateExceptionStatus,
} from "./api";
import { ageDays, buildDomainHealth, buildKpis, formatDomain, severityRank } from "./metrics";

type PageId =
  | "overview"
  | "domains"
  | "exceptions"
  | "rules"
  | "impact"
  | "exports";

const navItems: { id: PageId; label: string; icon: typeof Gauge }[] = [
  { id: "overview", label: "Executive Overview", icon: Gauge },
  { id: "domains", label: "Domain Health", icon: Boxes },
  { id: "exceptions", label: "Exception Backlog", icon: ClipboardList },
  { id: "rules", label: "Rule Catalog", icon: ShieldCheck },
  { id: "impact", label: "Impact Simulator", icon: Activity },
  { id: "exports", label: "Golden Master Export", icon: ArrowDownToLine },
];

const statuses: WorkflowStatus[] = ["open", "assigned", "in_review", "approved", "rejected", "resolved"];

function App() {
  const [activePage, setActivePage] = useState<PageId>("overview");
  const [data, setData] = useState<AppData | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [connection, setConnection] = useState<"checking" | "online" | "offline">("checking");

  async function refresh() {
    setLoading(true);
    setError(null);
    try {
      await healthCheck();
      setConnection("online");
      setData(await loadAppData());
    } catch (err) {
      setConnection("offline");
      setError(err instanceof Error ? err.message : "Unable to connect to API");
    } finally {
      setLoading(false);
    }
  }

  async function seedAndValidate() {
    setBusy(true);
    setError(null);
    try {
      await seedDirtyData();
      await runValidation();
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Seed and validation failed");
    } finally {
      setBusy(false);
    }
  }

  async function handleStatusChange(exception: ValidationException, status: WorkflowStatus) {
    setBusy(true);
    setError(null);
    try {
      const updated = await updateExceptionStatus(exception.id, status, exception.owner);
      setData((current) =>
        current
          ? {
              ...current,
              exceptions: current.exceptions.map((item) => (item.id === updated.id ? updated : item)),
            }
          : current,
      );
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Status update failed");
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    void refresh();
  }, []);

  const kpis = useMemo(() => (data ? buildKpis(data) : []), [data]);
  const domainHealth = useMemo(() => (data ? buildDomainHealth(data) : []), [data]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">MDG</div>
          <div>
            <strong>mdg-control-tower</strong>
            <span>Synthetic ERP master data</span>
          </div>
        </div>
        <nav className="nav-list" aria-label="Primary">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.id}
                className={activePage === item.id ? "nav-item active" : "nav-item"}
                onClick={() => setActivePage(item.id)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
        <div className="sidebar-note">
          <Database size={18} />
          <span>Local MVP: FastAPI + SQLite/PostgreSQL-ready SQLAlchemy.</span>
        </div>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <h1>{navItems.find((item) => item.id === activePage)?.label}</h1>
            <p>Supply chain master data quality, steward workflow, and planning impact visibility.</p>
          </div>
          <div className="topbar-actions">
            <ConnectionStatus status={connection} />
            <button className="secondary-button" onClick={() => void refresh()} disabled={loading || busy}>
              <RefreshCw size={16} />
              Refresh
            </button>
            <button className="primary-button" onClick={() => void seedAndValidate()} disabled={busy}>
              <FileCheck2 size={16} />
              Seed dirty data + validate
            </button>
          </div>
        </header>

        {error ? <div className="error-banner">{error}</div> : null}

        {loading ? (
          <LoadingState />
        ) : data ? (
          <>
            {activePage === "overview" ? <ExecutiveOverview data={data} kpis={kpis} domainHealth={domainHealth} /> : null}
            {activePage === "domains" ? <DomainHealthPage domainHealth={domainHealth} data={data} /> : null}
            {activePage === "exceptions" ? (
              <ExceptionBacklog data={data} onStatusChange={handleStatusChange} busy={busy} />
            ) : null}
            {activePage === "rules" ? <RuleCatalogPage data={data} /> : null}
            {activePage === "impact" ? <ImpactSimulatorPage data={data} /> : null}
            {activePage === "exports" ? <GoldenMasterExportPage data={data} /> : null}
          </>
        ) : (
          <EmptyState title="No data loaded" detail="Start the backend, seed synthetic data, and run validation." />
        )}
      </main>
    </div>
  );
}

function ConnectionStatus({ status }: { status: "checking" | "online" | "offline" }) {
  return (
    <div className={`connection ${status}`}>
      <span />
      {status === "online" ? "Backend online" : status === "offline" ? "Backend offline" : "Checking API"}
    </div>
  );
}

function LoadingState() {
  return (
    <section className="state-panel">
      <div className="spinner" />
      <h2>Loading control tower data</h2>
      <p>Reading FastAPI health, validation exceptions, rule catalog, master data, and impact estimates.</p>
    </section>
  );
}

function EmptyState({ title, detail }: { title: string; detail: string }) {
  return (
    <section className="state-panel">
      <AlertTriangle size={30} />
      <h2>{title}</h2>
      <p>{detail}</p>
    </section>
  );
}

function ExecutiveOverview({
  data,
  kpis,
  domainHealth,
}: {
  data: AppData;
  kpis: ReturnType<typeof buildKpis>;
  domainHealth: ReturnType<typeof buildDomainHealth>;
}) {
  const sortedExceptions = [...data.exceptions].sort((a, b) => severityRank(a) - severityRank(b)).slice(0, 6);
  return (
    <div className="page-stack">
      <section className="summary-strip">
        <div>
          <h2>Why this matters</h2>
          <p>
            Bad lead times, source lists, duplicate masters, and BOM references flow directly into MRP, inventory
            buffers, purchasing signals, and customer-service risk.
          </p>
        </div>
        <div className="summary-stat">
          <strong>{data.exceptions.length}</strong>
          <span>synthetic exceptions generated</span>
        </div>
      </section>

      <section className="kpi-grid">
        {kpis.map((kpi) => (
          <article className={`kpi-card ${kpi.tone}`} key={kpi.label}>
            <span>{kpi.label}</span>
            <strong>{kpi.value}</strong>
            <p>{kpi.detail}</p>
          </article>
        ))}
      </section>

      <section className="two-column">
        <div className="panel">
          <PanelHeader title="Domain Health" detail="Score by master-data domain" />
          <DomainBars domainHealth={domainHealth} />
        </div>
        <div className="panel">
          <PanelHeader title="Priority Exceptions" detail="Highest-severity failures for steward action" />
          <MiniExceptionList exceptions={sortedExceptions} />
        </div>
      </section>
    </div>
  );
}

function DomainHealthPage({ domainHealth, data }: { domainHealth: ReturnType<typeof buildDomainHealth>; data: AppData }) {
  return (
    <div className="page-stack">
      <section className="panel">
        <PanelHeader title="Domain-Level Health" detail="Records, exceptions, and quality score by supply-chain master-data domain" />
        <div className="domain-grid">
          {domainHealth.map((domain) => (
            <article className="domain-card" key={domain.domain}>
              <div>
                <h3>{formatDomain(domain.domain)}</h3>
                <span>{domain.records} records</span>
              </div>
              <strong>{domain.score}</strong>
              <ProgressBar value={domain.score} />
              <p>{domain.exceptions} open validation signals tied to this domain.</p>
            </article>
          ))}
        </div>
      </section>
      <section className="panel">
        <PanelHeader title="Seeded Domain Inventory" detail="Synthetic data only; designed for interview demo walkthroughs" />
        <div className="inventory-row">
          <MetricLine label="Materials" value={data.materials.length} />
          <MetricLine label="Suppliers" value={data.suppliers.length} />
          <MetricLine label="Plants" value={data.plants.length} />
          <MetricLine label="Source list records" value={data.supplierMaterials.length} />
          <MetricLine label="BOM rows" value={data.boms.length} />
        </div>
      </section>
    </div>
  );
}

function ExceptionBacklog({
  data,
  onStatusChange,
  busy,
}: {
  data: AppData;
  onStatusChange: (exception: ValidationException, status: WorkflowStatus) => Promise<void>;
  busy: boolean;
}) {
  const [severityFilter, setSeverityFilter] = useState("all");
  const filtered = data.exceptions
    .filter((item) => severityFilter === "all" || item.severity === severityFilter)
    .sort((a, b) => severityRank(a) - severityRank(b));

  return (
    <section className="panel">
      <PanelHeader title="Exception Backlog" detail="Steward workflow for validation failures generated by the Python rule engine" />
      <div className="table-toolbar">
        <label>
          Severity
          <select value={severityFilter} onChange={(event) => setSeverityFilter(event.target.value)}>
            <option value="all">All</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
          </select>
        </label>
        <span>{filtered.length} exceptions</span>
      </div>
      {filtered.length ? (
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Severity</th>
                <th>Domain</th>
                <th>Failed Rule</th>
                <th>Business Impact</th>
                <th>Owner</th>
                <th>Status</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((exception) => (
                <tr key={exception.id}>
                  <td>
                    <SeverityPill severity={exception.severity} />
                  </td>
                  <td>{formatDomain(exception.domain)}</td>
                  <td>
                    <strong>{exception.rule_code}</strong>
                    <span>{exception.rule_name}</span>
                  </td>
                  <td>{exception.business_impact}</td>
                  <td>{exception.owner ?? "Unassigned"}</td>
                  <td>
                    <select
                      value={exception.status}
                      disabled={busy}
                      onChange={(event) => void onStatusChange(exception, event.target.value as WorkflowStatus)}
                    >
                      {statuses.map((status) => (
                        <option key={status} value={status}>
                          {status.replace("_", " ")}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td>{ageDays(exception.created_at)}d ago</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <EmptyState title="No exceptions match this view" detail="Run validation against dirty seed data to populate the backlog." />
      )}
    </section>
  );
}

function RuleCatalogPage({ data }: { data: AppData }) {
  return (
    <section className="panel">
      <PanelHeader title="Rule Catalog" detail="Transparent Python validation rules mapped to supply-chain planning impact" />
      <div className="rule-list">
        {data.rules.map((rule) => (
          <article className="rule-row" key={rule.code}>
            <div>
              <SeverityPill severity={rule.severity} />
              <strong>{rule.code}</strong>
            </div>
            <h3>{rule.name}</h3>
            <p>{rule.description}</p>
            <span>{rule.business_impact}</span>
          </article>
        ))}
      </div>
    </section>
  );
}

function ImpactSimulatorPage({ data }: { data: AppData }) {
  return (
    <div className="page-stack">
      <section className="impact-hero">
        <div>
          <h2>Planning Impact Simulator</h2>
          <p>
            This MVP estimates the operational exposure created by bad lead time, MOQ, source-list, safety-stock, and
            referential-integrity master data. It is synthetic and directional, not a financial forecast.
          </p>
        </div>
        <div className="impact-score">
          <span>Planning volatility index</span>
          <strong>{data.impact.planning_volatility_index.toFixed(1)}</strong>
        </div>
      </section>
      <section className="kpi-grid compact">
        <article className="kpi-card bad">
          <span>Inventory distortion</span>
          <strong>{data.impact.inventory_distortion_percent.toFixed(1)}%</strong>
          <p>{data.impact.estimated_excess_inventory_units} estimated excess units exposed</p>
        </article>
        <article className="kpi-card warn">
          <span>Service-risk exposure</span>
          <strong>{data.impact.service_risk_exposure_percent.toFixed(1)}%</strong>
          <p>{data.impact.estimated_stockout_risk_units} estimated shortage-risk units exposed</p>
        </article>
        <article className="kpi-card neutral">
          <span>Impacted materials</span>
          <strong>{data.impact.impacted_materials}</strong>
          <p>Material keys touched by current exception signals</p>
        </article>
      </section>
      <section className="panel">
        <PanelHeader title="Impact Drivers" detail="How dirty master data creates planning noise" />
        <div className="driver-list">
          {data.impact.drivers.map((driver) => (
            <article className="driver-row" key={driver.driver}>
              <div>
                <strong>{driver.driver}</strong>
                <span>{driver.rule_code}</span>
              </div>
              <MetricLine label="Exceptions" value={driver.exceptions} />
              <p>{driver.impact}</p>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}

function GoldenMasterExportPage({ data }: { data: AppData }) {
  const domains = [
    { id: "materials", label: "Materials", rows: data.materials.length },
    { id: "suppliers", label: "Suppliers", rows: data.suppliers.length },
    { id: "boms", label: "BOMs", rows: data.boms.length },
    { id: "source-lists", label: "Source Lists", rows: data.supplierMaterials.length },
  ] as const;

  return (
    <div className="page-stack">
      <section className="summary-strip">
        <div>
          <h2>Clean/export-ready master data</h2>
          <p>
            Golden master exports exclude unresolved critical and high-severity records where the record key maps to a
            validation exception. This keeps the demo honest: synthetic data is labeled and export logic is transparent.
          </p>
        </div>
        <GitBranch size={36} />
      </section>
      <section className="export-grid">
        {domains.map((domain) => (
          <article className="export-card" key={domain.id}>
            <h3>{domain.label}</h3>
            <p>{domain.rows} synthetic records available before quality filters.</p>
            <a href={exportUrl(domain.id)} target="_blank" rel="noreferrer">
              Download CSV
            </a>
          </article>
        ))}
      </section>
    </div>
  );
}

function PanelHeader({ title, detail }: { title: string; detail: string }) {
  return (
    <div className="panel-header">
      <div>
        <h2>{title}</h2>
        <p>{detail}</p>
      </div>
    </div>
  );
}

function DomainBars({ domainHealth }: { domainHealth: ReturnType<typeof buildDomainHealth> }) {
  return (
    <div className="bar-list">
      {domainHealth.map((domain) => (
        <div className="bar-row" key={domain.domain}>
          <span>{formatDomain(domain.domain)}</span>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${domain.score}%` }} />
          </div>
          <strong>{domain.score}</strong>
        </div>
      ))}
    </div>
  );
}

function MiniExceptionList({ exceptions }: { exceptions: ValidationException[] }) {
  if (!exceptions.length) {
    return <EmptyState title="No visible exceptions" detail="The current database has no validation backlog." />;
  }

  return (
    <div className="mini-list">
      {exceptions.map((exception) => (
        <article key={exception.id}>
          <SeverityPill severity={exception.severity} />
          <div>
            <strong>{exception.rule_code}</strong>
            <span>{exception.message}</span>
          </div>
        </article>
      ))}
    </div>
  );
}

function SeverityPill({ severity }: { severity: string }) {
  return <span className={`severity ${severity}`}>{severity}</span>;
}

function ProgressBar({ value }: { value: number }) {
  return (
    <div className="progress" aria-label={`Score ${value}`}>
      <div style={{ width: `${value}%` }} />
    </div>
  );
}

function MetricLine({ label, value }: { label: string; value: number }) {
  return (
    <div className="metric-line">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

export default App;

