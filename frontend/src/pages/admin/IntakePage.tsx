import { useState } from "react";
import { useTranslation } from "react-i18next";
import FeedbackForm from "@/components/FeedbackForm";
import { submitAgentFeedback } from "@/services/feedback";

/** Saisie terrain par un agent (US-03). Réutilise le formulaire commun. */
export default function IntakePage() {
  const { t } = useTranslation();
  const [savedCode, setSavedCode] = useState<string | null>(null);

  return (
    <div className="card">
      <h1>{t("intake.title")}</h1>
      {savedCode && (
        <p className="badge badge--TRAITE" style={{ display: "inline-block" }}>
          {t("intake.saved")} : <strong>{savedCode}</strong>
        </p>
      )}
      <FeedbackForm
        submitFn={submitAgentFeedback}
        onSubmitted={(r) => {
          setSavedCode(r.tracking_code);
          window.scrollTo(0, 0);
        }}
      />
    </div>
  );
}
