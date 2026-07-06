import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import StatusBadge from "@/components/StatusBadge";
import Icon from "@/components/Icon";
import EmptyState from "@/components/EmptyState";
import Skeleton from "@/components/Skeleton";
import {
  listFeedbacks,
  type FeedbackListItem,
  type Paginated,
  type SlaState,
} from "@/services/admin";

const STATUSES = ["RECU", "EN_ANALYSE", "ASSIGNE", "TRAITE", "CLOTURE", "ROUVERT"];
const TYPES = ["PLAINTE", "QUESTION", "SUGGESTION", "APPRECIATION"];

function SlaTag({ state }: { state: SlaState }) {
  const { t } = useTranslation();
  if (state === "overdue")
    return <span className="badge badge--danger"><Icon name="alert" size={12} /> {t("admin.list.overdue")}</span>;
  if (state === "closed")
    return <span className="badge badge--success"><Icon name="check" size={12} /></span>;
  return <span className="badge badge--muted"><Icon name="clock" size={12} /> {t("admin.list.onTime")}</span>;
}

export default function FeedbackListPage() {
  const { t } = useTranslation();
  const [data, setData] = useState<Paginated<FeedbackListItem> | null>(null);
  const [status, setStatus] = useState("");
  const [type, setType] = useState("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [ordering, setOrdering] = useState("-received_at");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    listFeedbacks({ status, feedback_type: type, search, page, ordering })
      .then(setData)
      .finally(() => setLoading(false));
  }, [status, type, search, page, ordering]);

  function sortBy(field: string) {
    setPage(1);
    setOrdering((cur) => (cur === field ? `-${field}` : field));
  }
  function arrow(field: string) {
    if (ordering === field) return " ▲";
    if (ordering === `-${field}`) return " ▼";
    return "";
  }

  return (
    <div className="stack">
      <div className="page-head">
        <h1>{t("admin.list.title")}</h1>
        {data && <span className="badge badge--muted">{data.count} cas</span>}
      </div>

      <div className="card">
        <div className="row" style={{ alignItems: "flex-end" }}>
          <div className="field" style={{ margin: 0, minWidth: 150 }}>
            <label>{t("admin.list.status")}</label>
            <select value={status} onChange={(e) => { setPage(1); setStatus(e.target.value); }}>
              <option value="">{t("admin.all")}</option>
              {STATUSES.map((s) => <option key={s} value={s}>{t(`status.${s}`)}</option>)}
            </select>
          </div>
          <div className="field" style={{ margin: 0, minWidth: 150 }}>
            <label>{t("admin.list.type")}</label>
            <select value={type} onChange={(e) => { setPage(1); setType(e.target.value); }}>
              <option value="">{t("admin.all")}</option>
              {TYPES.map((tp) => <option key={tp} value={tp}>{t(`type.${tp}`)}</option>)}
            </select>
          </div>
          <div className="field" style={{ margin: 0, flex: 1, minWidth: 180 }}>
            <label htmlFor="fb-search">{t("admin.search")}</label>
            <div style={{ position: "relative" }}>
              <span style={{ position: "absolute", left: 10, top: 10, color: "var(--c-muted)" }}>
                <Icon name="search" size={18} />
              </span>
              <input id="fb-search" aria-label={t("a11y.search")} style={{ paddingLeft: 36 }} value={search}
                onChange={(e) => { setPage(1); setSearch(e.target.value); }} />
            </div>
          </div>
        </div>
      </div>

      <div className="card" style={{ padding: 0 }}>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>{t("admin.list.code")}</th>
                <th className="th-sort" onClick={() => sortBy("feedback_type")}
                  aria-sort={ordering.includes("feedback_type") ? "other" : "none"}>
                  {t("admin.list.type")}<span className="arrow">{arrow("feedback_type")}</span>
                </th>
                <th>{t("admin.list.program")}</th>
                <th className="th-sort" onClick={() => sortBy("status")}>
                  {t("admin.list.status")}<span className="arrow">{arrow("status")}</span>
                </th>
                <th>{t("admin.list.sla")}</th>
                <th className="th-sort" onClick={() => sortBy("received_at")}>
                  {t("admin.list.received")}<span className="arrow">{arrow("received_at")}</span>
                </th>
                <th>{t("admin.list.assignedTo")}</th>
              </tr>
            </thead>
            <tbody>
              {loading && !data && (
                <tr><td colSpan={7}><Skeleton lines={5} /></td></tr>
              )}
              {data?.results.map((f) => (
                <tr key={f.id}>
                  <td><Link to={`/admin/feedbacks/${f.id}`}>{f.tracking_code}</Link></td>
                  <td>{t(`type.${f.feedback_type}`)}</td>
                  <td>{f.program ?? "—"}</td>
                  <td><StatusBadge status={f.status} /></td>
                  <td><SlaTag state={f.sla_state} /></td>
                  <td className="muted">{new Date(f.received_at).toLocaleDateString()}</td>
                  <td>{f.assigned_to ?? <span className="muted">{t("admin.list.unassigned")}</span>}</td>
                </tr>
              ))}
              {data && data.count === 0 && !loading && (
                <tr><td colSpan={7}><EmptyState message={t("admin.list.empty")} /></td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {data && (data.next || data.previous) && (
        <div className="row row--between">
          <button className="btn btn--ghost btn--sm" disabled={!data.previous} onClick={() => setPage((p) => p - 1)}>
            <Icon name="back" /> {t("admin.list.prev")}
          </button>
          <span className="muted">Page {page}</span>
          <button className="btn btn--ghost btn--sm" disabled={!data.next} onClick={() => setPage((p) => p + 1)}>
            {t("admin.list.next")}
          </button>
        </div>
      )}
    </div>
  );
}
