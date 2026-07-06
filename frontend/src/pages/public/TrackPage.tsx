import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link, useNavigate, useParams } from "react-router-dom";
import StatusStepper from "@/components/StatusStepper";
import Icon from "@/components/Icon";
import { trackFeedback, type TrackResult } from "@/services/feedback";

export default function TrackPage() {
  const { t } = useTranslation();
  const { trackingCode } = useParams();
  const [code, setCode] = useState(trackingCode ?? "");
  const [result, setResult] = useState<TrackResult | null>(null);
  const [notFound, setNotFound] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  async function load(c: string) {
    setLoading(true);
    setNotFound(false);
    setResult(null);
    try {
      setResult(await trackFeedback(c));
    } catch {
      setNotFound(true);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (trackingCode) load(trackingCode);
  }, [trackingCode]);

  return (
    <div className="container stack">
      <div className="card">
        <div className="card__title"><Icon name="search" /><h1 style={{ fontSize: "1.3rem" }}>{t("public.trackTitle")}</h1></div>
        <p className="muted">{t("public.trackHelp")}</p>
        <div className="row" style={{ marginTop: "var(--sp-3)" }}>
          <input
            style={{ flex: 1, minWidth: 220 }}
            value={code}
            placeholder={t("public.trackPlaceholder")}
            onChange={(e) => setCode(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter" && code.trim()) navigate(`/feedback/track/${code.trim()}`); }}
          />
          <button className="btn" disabled={!code.trim()} onClick={() => navigate(`/feedback/track/${code.trim()}`)}>
            <Icon name="search" /> {t("nav.track")}
          </button>
        </div>
      </div>

      {loading && <p className="muted">{t("common.loading")}</p>}

      {notFound && (
        <div className="banner banner--warning"><Icon name="alert" /><div>{t("trackResult.notFound")}</div></div>
      )}

      {result && (
        <div className="card">
          <div className="row row--between">
            <h2 style={{ margin: 0 }}>{result.tracking_code}</h2>
            <span className="badge badge--muted">{t(`type.${result.feedback_type}`)}</span>
          </div>
          <p className="muted">
            {result.program && <>{t("trackResult.program")}: {result.program} · </>}
            {t("trackResult.receivedAt")} {new Date(result.received_at).toLocaleDateString()}
          </p>

          <h3 style={{ marginTop: "var(--sp-4)" }}>{t("trackResult.currentStatus")}</h3>
          <StatusStepper status={result.status} />

          <h3 style={{ marginTop: "var(--sp-4)" }}>{t("trackResult.response")}</h3>
          {result.response ? (
            <p className="quote">{result.response.content}</p>
          ) : (
            <div className="banner banner--info"><Icon name="clock" /><div>{t("trackResult.noResponseYet")}</div></div>
          )}

          <p style={{ marginTop: "var(--sp-4)" }}>
            <Link className="btn btn--ghost btn--sm" to="/feedback/new">{t("trackResult.another")}</Link>
          </p>
        </div>
      )}
    </div>
  );
}
