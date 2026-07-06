import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router-dom";
import StatusBadge from "@/components/StatusBadge";
import StatusStepper from "@/components/StatusStepper";
import Icon from "@/components/Icon";
import Skeleton from "@/components/Skeleton";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { useSetBreadcrumb } from "@/hooks/useBreadcrumb";
import {
  assignFeedback,
  closeFeedback,
  downloadAttachment,
  getFeedback,
  listAssignees,
  listResponseTemplates,
  referFeedback,
  reopenFeedback,
  respondFeedback,
  transitionFeedback,
  type Assignee,
  type FeedbackDetail,
  type ResponseTemplate,
} from "@/services/admin";
import type { Status } from "@/types";

const NEXT: Record<Status, Status[]> = {
  RECU: ["EN_ANALYSE", "ASSIGNE"],
  EN_ANALYSE: ["ASSIGNE", "RECU"],
  ASSIGNE: ["TRAITE", "EN_ANALYSE"],
  TRAITE: ["EN_ANALYSE"],
  CLOTURE: [],
  ROUVERT: ["EN_ANALYSE", "ASSIGNE"],
};

export default function FeedbackDetailPage() {
  const { t } = useTranslation();
  const { id } = useParams();
  const { hasRole } = useAuth();
  const { toast } = useToast();
  const [fb, setFb] = useState<FeedbackDetail | null>(null);
  const [assignees, setAssignees] = useState<Assignee[]>([]);
  const [responseText, setResponseText] = useState("");
  const [targetStatus, setTargetStatus] = useState<Status | "">("");
  const [assignTo, setAssignTo] = useState("");
  const [templates, setTemplates] = useState<ResponseTemplate[]>([]);
  const [refer, setRefer] = useState({ service_name: "", contact: "", notes: "", consent_documented: false });
  useSetBreadcrumb(fb?.tracking_code ?? null);

  async function reload() {
    if (id) setFb(await getFeedback(id));
  }
  useEffect(() => {
    reload();
    listAssignees().then(setAssignees).catch(() => setAssignees([]));
    listResponseTemplates().then(setTemplates).catch(() => setTemplates([]));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  async function run(fn: () => Promise<unknown>) {
    try {
      await fn();
      await reload();
      toast(t("admin.detail.actionDone"), "success");
    } catch (e: unknown) {
      const detail = (e as { response?: { data?: Record<string, unknown> } })?.response?.data;
      const raw = detail ? (Object.values(detail)[0] as unknown) : null;
      const text = Array.isArray(raw) ? String(raw[0]) : raw ? String(raw) : t("admin.detail.actionError");
      toast(text, "error");
    }
  }

  if (!fb) {
    return (
      <div className="stack">
        <div className="card"><Skeleton lines={2} /></div>
        <div className="card"><Skeleton lines={5} /></div>
      </div>
    );
  }
  const canSupervise = hasRole("SUPERVISEUR", "ADMIN");
  const isClosed = fb.status === "CLOTURE";

  return (
    <div className="stack">
      <Link to="/admin/feedbacks" className="row" style={{ gap: 6, color: "var(--c-muted)" }}>
        <Icon name="back" size={16} /> {t("admin.detail.back")}
      </Link>

      <div className="card">
        <div className="row row--between">
          <h1 style={{ margin: 0 }}>{fb.tracking_code}</h1>
          <StatusBadge status={fb.status} />
        </div>
        <div style={{ marginTop: "var(--sp-3)" }}>
          <StatusStepper status={fb.status} />
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card__title"><Icon name="message" /><h3>{t("admin.detail.info")}</h3></div>
          <dl className="dl">
            <dt>{t("admin.detail.channel")}</dt><dd>{fb.channel}</dd>
            <dt>{t("admin.list.type")}</dt><dd>{t(`type.${fb.feedback_type}`)}</dd>
            <dt>{t("admin.list.program")}</dt><dd>{fb.program ?? "—"}</dd>
            <dt>{t("admin.detail.receivedAt")}</dt><dd>{new Date(fb.received_at).toLocaleString()}</dd>
            <dt>{t("admin.detail.dueAt")}</dt><dd>{fb.due_at ? new Date(fb.due_at).toLocaleString() : "—"}</dd>
            <dt>{t("admin.list.assignedTo")}</dt><dd>{fb.assigned_to ?? t("admin.list.unassigned")}</dd>
            <dt>{t("admin.detail.submitter")}</dt>
            <dd>{fb.submitter?.is_anonymous ? t("admin.detail.anonymous") : (fb.submitter?.phone || fb.submitter?.email || fb.submitter?.name || "—")}</dd>
          </dl>
        </div>

        <div className="card">
          <div className="card__title"><Icon name="tag" /><h3>{t("admin.detail.message")}</h3></div>
          <p className="quote">{fb.message}</p>
          {fb.attachments.length > 0 && (
            <div style={{ marginTop: "var(--sp-3)" }}>
              <strong style={{ fontSize: "0.85rem" }}>{t("admin.detail.attachments")}</strong>
              <ul style={{ margin: "var(--sp-1) 0 0" }}>
                {fb.attachments.map((a) => (
                  <li key={a.id}>
                    <button className="btn btn--ghost btn--sm" onClick={() => downloadAttachment(fb.id, a, "admin")}>
                      <Icon name="download" size={14} /> {a.filename} ({Math.round(a.size / 1024)} Ko)
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      {/* Panneau de traitement */}
      <div className="card">
        <div className="card__title"><Icon name="settings" /><h3>{t("admin.detail.processing")}</h3></div>

        {!isClosed && (
          <div className="row" style={{ alignItems: "flex-end", marginBottom: "var(--sp-4)" }}>
            <div className="field" style={{ margin: 0, minWidth: 180 }}>
              <label>{t("admin.detail.changeStatus")}</label>
              <select value={targetStatus} onChange={(e) => setTargetStatus(e.target.value as Status)}>
                <option value="">—</option>
                {NEXT[fb.status].map((s) => <option key={s} value={s}>{t(`status.${s}`)}</option>)}
              </select>
            </div>
            <button className="btn btn--ghost" disabled={!targetStatus}
              onClick={() => run(() => transitionFeedback(fb.id, targetStatus as Status))}>
              {t("admin.detail.apply")}
            </button>

            {canSupervise && (
              <>
                <div className="field" style={{ margin: 0, minWidth: 180 }}>
                  <label>{t("admin.detail.assignTo")}</label>
                  <select value={assignTo} onChange={(e) => setAssignTo(e.target.value)}>
                    <option value="">—</option>
                    {assignees.map((a) => <option key={a.id} value={a.id}>{a.username} ({a.role})</option>)}
                  </select>
                </div>
                <button className="btn btn--ghost" disabled={!assignTo} onClick={() => run(() => assignFeedback(fb.id, assignTo))}>
                  <Icon name="users" /> {t("admin.detail.assign")}
                </button>
              </>
            )}
          </div>
        )}

        {!isClosed && (
          <div className="field" style={{ marginBottom: "var(--sp-3)" }}>
            <label>{t("admin.detail.responseLabel")}</label>
            {templates.length > 0 && (
              <select
                value=""
                style={{ marginBottom: "var(--sp-2)" }}
                onChange={(e) => {
                  const tpl = templates.find((x) => x.id === e.target.value);
                  if (tpl) setResponseText(tpl.content);
                }}
              >
                <option value="">{t("admin.detail.useTemplate")}</option>
                {templates.map((tpl) => (
                  <option key={tpl.id} value={tpl.id}>{tpl.name}</option>
                ))}
              </select>
            )}
            <textarea rows={3} value={responseText} placeholder={t("admin.detail.responsePlaceholder")}
              onChange={(e) => setResponseText(e.target.value)} />
            <small className="muted">{t("admin.detail.closeHint")}</small>
          </div>
        )}

        {!isClosed && (
          <div className="row">
            <button className="btn btn--ghost" disabled={!responseText.trim()}
              onClick={() => run(async () => { await respondFeedback(fb.id, responseText); })}>
              {t("admin.detail.saveResponse")}
            </button>
            <button className="btn btn--success" disabled={!responseText.trim() || fb.status !== "TRAITE"}
              onClick={() => run(() => closeFeedback(fb.id, responseText))}>
              <Icon name="check" /> {t("admin.detail.close")}
            </button>
          </div>
        )}

        {isClosed && canSupervise && (
          <button className="btn btn--ghost" onClick={() => run(() => reopenFeedback(fb.id))}>
            {t("admin.detail.reopen")}
          </button>
        )}
      </div>

      {/* Référencement externe */}
      <div className="card">
        <div className="card__title"><Icon name="tag" /><h3>{t("admin.detail.referral")}</h3></div>
        {fb.referrals.length === 0 && <p className="muted">{t("admin.detail.noReferrals")}</p>}
        {fb.referrals.map((r) => (
          <p key={r.id} className="quote" style={{ marginBottom: "var(--sp-2)" }}>
            <strong>{t("admin.detail.referredTo")} : {r.service_name}</strong>
            {r.contact ? ` · ${r.contact}` : ""}
            {r.notes ? ` — ${r.notes}` : ""}
            {r.consent_documented ? " · ✓ consentement" : ""}
          </p>
        ))}
        {!isClosed && (
          <div className="add-panel" style={{ marginTop: "var(--sp-3)" }}>
            <div className="row">
              <input style={{ flex: 1, minWidth: 180 }} placeholder={t("admin.detail.referService")}
                value={refer.service_name} onChange={(e) => setRefer({ ...refer, service_name: e.target.value })} />
              <input style={{ flex: 1, minWidth: 140 }} placeholder={t("admin.detail.referContact")}
                value={refer.contact} onChange={(e) => setRefer({ ...refer, contact: e.target.value })} />
            </div>
            <textarea rows={2} style={{ marginTop: "var(--sp-2)" }} placeholder={t("admin.detail.referNotes")}
              value={refer.notes} onChange={(e) => setRefer({ ...refer, notes: e.target.value })} />
            <label className="consent" style={{ marginTop: "var(--sp-2)" }}>
              <input type="checkbox" checked={refer.consent_documented}
                onChange={(e) => setRefer({ ...refer, consent_documented: e.target.checked })} />
              <span>{t("admin.detail.referConsent")}</span>
            </label>
            <div style={{ marginTop: "var(--sp-2)" }}>
              <button className="btn btn--ghost" disabled={!refer.service_name.trim()}
                onClick={() => run(async () => {
                  await referFeedback(fb.id, refer);
                  setRefer({ service_name: "", contact: "", notes: "", consent_documented: false });
                })}>
                {t("admin.detail.referAdd")}
              </button>
            </div>
          </div>
        )}
      </div>

      {fb.response && (
        <div className="card">
          <div className="card__title"><Icon name="send" /><h3>{t("admin.detail.response")}</h3></div>
          <p className="quote">{fb.response.content}</p>
        </div>
      )}

      <div className="card">
        <div className="card__title"><Icon name="clock" /><h3>{t("admin.detail.history")}</h3></div>
        {fb.actions.length === 0 && <p className="muted">{t("admin.detail.noActions")}</p>}
        <ul className="timeline">
          {fb.actions.map((a) => (
            <li key={a.id} className="timeline__item">
              <span className="timeline__dot" />
              <div className="timeline__title">{a.action_type}{a.actor ? ` · ${a.actor}` : ""}</div>
              {a.description && <div>{a.description}</div>}
              <div className="timeline__meta">{new Date(a.created_at).toLocaleString()}</div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
