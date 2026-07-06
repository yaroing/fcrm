import { useTranslation } from "react-i18next";
import { Link, Navigate, useLocation } from "react-router-dom";
import Icon from "@/components/Icon";

export default function ConfirmationPage() {
  const { t } = useTranslation();
  const location = useLocation();
  const code = (location.state as { code?: string } | null)?.code;

  // Accès direct sans soumission : on renvoie vers le formulaire.
  if (!code) return <Navigate to="/feedback/new" replace />;

  return (
    <div className="container">
    <div className="card">
      <div className="brand__logo" style={{ background: "var(--c-success)", marginBottom: "var(--sp-3)" }}>
        <Icon name="check" size={28} />
      </div>
      <h1>{t("confirm.title")}</h1>
      <p>{t("confirm.yourCode")} :</p>
      <p
        style={{
          fontSize: "1.5rem",
          fontWeight: 700,
          letterSpacing: "1px",
          color: "var(--c-primary)",
        }}
      >
        {code}
      </p>
      <p className="muted">{t("confirm.keepCode")}</p>
      <p style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
        <Link className="btn" to={`/feedback/track/${code}`}>
          {t("confirm.trackNow")}
        </Link>
        <Link to="/feedback/new">{t("confirm.newMessage")}</Link>
      </p>
    </div>
    </div>
  );
}
