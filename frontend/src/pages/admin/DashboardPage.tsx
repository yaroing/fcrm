import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import Icon from "@/components/Icon";
import Skeleton from "@/components/Skeleton";
import { HBars, TrendChart } from "@/components/Charts";
import {
  getByProgram,
  getSummary,
  getTrends,
  type ProgramStat,
  type Summary,
  type TrendWeek,
  exportCsvUrl,
  exportPdfUrl,
} from "@/services/dashboard";
import { tokenStore } from "@/services/api";

type Variant = "info" | "success" | "warning" | "danger" | "violet";

function Kpi({ icon, label, value, variant }: { icon: string; label: string; value: string | number; variant: Variant }) {
  return (
    <div className={`kpi kpi--${variant}`}>
      <div className="kpi__icon"><Icon name={icon} /></div>
      <div>
        <div className="kpi__value">{value}</div>
        <div className="kpi__label">{label}</div>
      </div>
    </div>
  );
}

async function download(url: string, filename: string) {
  const resp = await fetch(url, { headers: { Authorization: `Bearer ${tokenStore.access}` } });
  const blob = await resp.blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.click();
  URL.revokeObjectURL(link.href);
}

export default function DashboardPage() {
  const { t } = useTranslation();
  const [summary, setSummary] = useState<Summary | null>(null);
  const [trends, setTrends] = useState<TrendWeek[]>([]);
  const [programs, setPrograms] = useState<ProgramStat[]>([]);

  useEffect(() => {
    getSummary().then(setSummary).catch(() => {});
    getTrends().then(setTrends).catch(() => {});
    getByProgram().then(setPrograms).catch(() => {});
  }, []);

  if (!summary) {
    return (
      <div className="stack">
        <div className="kpi-grid">
          {Array.from({ length: 5 }).map((_, i) => (
            <div className="kpi" key={i} style={{ display: "block" }}><Skeleton lines={2} /></div>
          ))}
        </div>
        <div className="grid-2">
          <div className="card"><Skeleton lines={5} /></div>
          <div className="card"><Skeleton lines={5} /></div>
        </div>
      </div>
    );
  }

  const slaVariant: Variant =
    summary.sla_compliance_rate >= 90 ? "success" : summary.sla_compliance_rate >= 70 ? "warning" : "danger";

  return (
    <div className="stack">
      <div className="page-head">
        <h1>{t("nav.dashboard")}</h1>
        <div className="row">
          <button className="btn btn--ghost btn--sm" onClick={() => download(exportCsvUrl, "feedbacks.csv")}>
            <Icon name="download" /> CSV
          </button>
          <button className="btn btn--ghost btn--sm" onClick={() => download(exportPdfUrl, "rapport_fcrm.pdf")}>
            <Icon name="download" /> PDF
          </button>
        </div>
      </div>

      <div className="kpi-grid">
        <Kpi icon="message" label={t("kpi.total")} value={summary.total} variant="info" />
        <Kpi icon="check" label={t("kpi.slaOk")} value={`${summary.sla_compliance_rate}%`} variant={slaVariant} />
        <Kpi icon="check" label={t("kpi.closure")} value={`${summary.closure_with_response_rate}%`} variant="success" />
        <Kpi icon="alert" label={t("kpi.overdue")} value={summary.overdue_count} variant={summary.overdue_count > 0 ? "danger" : "success"} />
        <Kpi icon="clock" label={t("kpi.avgHours")} value={`${summary.avg_resolution_hours}h`} variant="warning" />
        {summary.sensitive_count !== undefined && (
          <Kpi icon="psea" label={t("kpi.sensitive")} value={summary.sensitive_count} variant="violet" />
        )}
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card__title"><Icon name="tag" /><h3>{t("kpi.byType")}</h3></div>
          <HBars data={summary.by_type} labelFor={(k) => t(`type.${k}`, k)} />
        </div>
        <div className="card">
          <div className="card__title"><Icon name="dashboard" /><h3>{t("kpi.trend")}</h3></div>
          <TrendChart data={trends.map((w) => ({ label: w.week_start, value: w.count }))} />
        </div>
      </div>

      <div className="card">
        <div className="card__title"><Icon name="folder" /><h3>{t("kpi.byProgram")}</h3></div>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>{t("admin.list.program")}</th><th>{t("kpi.total")}</th>
                <th>{t("kpi.closure")}</th><th>{t("kpi.avgHours")}</th>
              </tr>
            </thead>
            <tbody>
              {programs.map((p) => (
                <tr key={p.program_id ?? p.name}>
                  <td>{p.name}</td><td>{p.count}</td><td>{p.closure_rate}%</td><td>{p.avg_hours}h</td>
                </tr>
              ))}
              {programs.length === 0 && <tr><td colSpan={4} className="muted">—</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
