import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import StatusBadge from "@/components/StatusBadge";
import Icon from "@/components/Icon";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { downloadAttachment, type FeedbackDetail, type FeedbackListItem } from "@/services/admin";
import {
  addPseaNote,
  closePsea,
  confirmPsea,
  getPsea,
  listPsea,
  reclassifyPsea,
} from "@/services/psea";

export default function PseaPage() {
  const { t } = useTranslation();
  const { hasRole } = useAuth();
  const { toast } = useToast();
  const readOnly = !hasRole("PSEA_FOCAL_POINT");
  const [items, setItems] = useState<FeedbackListItem[]>([]);
  const [selected, setSelected] = useState<FeedbackDetail | null>(null);
  const [note, setNote] = useState("");
  const [reason, setReason] = useState("");

  async function reloadList() {
    setItems((await listPsea()).results);
  }
  useEffect(() => { reloadList(); }, []);

  async function open(id: string) {
    setSelected(await getPsea(id));
  }

  async function run(fn: () => Promise<unknown>, keepDetail = true) {
    try {
      const res = (await fn()) as FeedbackDetail | undefined;
      await reloadList();
      if (keepDetail && res && "id" in res) setSelected(res);
      else setSelected(null);
      toast(t("admin.detail.actionDone"), "success");
    } catch {
      toast(t("admin.detail.actionError"), "error");
    }
  }

  return (
    <div className="stack">
      <div className="page-head">
        <h1><Icon name="psea" /> {t("admin.psea.listTitle")}</h1>
      </div>

      <div className="banner banner--warning">
        <Icon name="alert" />
        <div>
          {t("admin.psea.warning")}
          {readOnly && <div style={{ marginTop: 4 }}><strong>{t("admin.psea.readOnly")}</strong></div>}
        </div>
      </div>

      <div className="card" style={{ padding: 0 }}>
        <div className="table-wrap">
          <table className="table">
            <tbody>
              {items.length === 0 && <tr><td className="muted center">{t("admin.psea.empty")}</td></tr>}
              {items.map((f) => (
                <tr key={f.id}>
                  <td><strong>{f.tracking_code}</strong></td>
                  <td><StatusBadge status={f.status} /></td>
                  <td style={{ textAlign: "right" }}>
                    <button className="btn btn--ghost btn--sm" onClick={() => open(f.id)}>{t("admin.psea.open")}</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {selected && (
        <div className="card">
          <div className="row row--between">
            <h2 style={{ margin: 0 }}>{selected.tracking_code}</h2>
            <StatusBadge status={selected.status} />
          </div>
          <p className="quote" style={{ borderColor: "var(--c-danger)", marginTop: "var(--sp-3)" }}>{selected.message}</p>
          {selected.attachments.length > 0 && (
            <ul style={{ margin: "var(--sp-2) 0" }}>
              {selected.attachments.map((a) => (
                <li key={a.id}>
                  <button className="btn btn--ghost btn--sm" onClick={() => downloadAttachment(selected.id, a, "psea")}>
                    <Icon name="download" size={14} /> {a.filename} ({Math.round(a.size / 1024)} Ko)
                  </button>
                </li>
              ))}
            </ul>
          )}
          {selected.submitter && !selected.submitter.is_anonymous && (
            <p className="muted">{t("admin.detail.submitter")}: {selected.submitter.phone || selected.submitter.email}</p>
          )}

          {!readOnly && selected.status !== "CLOTURE" && (
            <div className="stack" style={{ marginTop: "var(--sp-4)" }}>
              <div className="row">
                <button className="btn btn--ghost" onClick={() => run(() => confirmPsea(selected.id))}>
                  <Icon name="check" /> {t("admin.psea.confirm")}
                </button>
              </div>

              <div className="field" style={{ margin: 0 }}>
                <label>{t("admin.psea.reclassify")}</label>
                <div className="row">
                  <input style={{ flex: 1 }} placeholder={t("admin.psea.reclassifyReason")} value={reason}
                    onChange={(e) => setReason(e.target.value)} />
                  <button className="btn btn--ghost" onClick={() => run(() => reclassifyPsea(selected.id, reason), false)}>
                    {t("admin.psea.reclassify")}
                  </button>
                </div>
              </div>

              <div className="field" style={{ margin: 0 }}>
                <label>{t("admin.psea.addNote")}</label>
                <textarea rows={2} placeholder={t("admin.psea.notePlaceholder")} value={note}
                  onChange={(e) => setNote(e.target.value)} />
                <div className="row" style={{ marginTop: "var(--sp-2)" }}>
                  <button className="btn btn--ghost" disabled={!note.trim()}
                    onClick={() => run(async () => { const r = await addPseaNote(selected.id, note); setNote(""); return r; })}>
                    {t("admin.psea.addNote")}
                  </button>
                </div>
              </div>

              <div className="banner banner--info">
                <Icon name="alert" />
                <div>{t("admin.psea.neutralInfo")}</div>
              </div>
              <div className="row">
                <button className="btn btn--success" onClick={() => run(() => closePsea(selected.id, note))}>
                  <Icon name="check" /> {t("admin.psea.close")}
                </button>
              </div>
            </div>
          )}

          <div className="card__title" style={{ marginTop: "var(--sp-5)" }}><Icon name="clock" /><h3>{t("admin.detail.history")}</h3></div>
          <ul className="timeline">
            {selected.actions.map((a) => (
              <li key={a.id} className="timeline__item">
                <span className="timeline__dot" />
                <div className="timeline__title">{a.action_type}</div>
                {a.description && <div>{a.description}</div>}
                <div className="timeline__meta">{new Date(a.created_at).toLocaleString()}</div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
