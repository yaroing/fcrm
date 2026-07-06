import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router-dom";
import FeedbackForm from "@/components/FeedbackForm";
import { submitFeedback } from "@/services/feedback";

export default function FeedbackFormPage() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  return (
    <div className="container">
      <div className="card">
        <h1>{t("public.formTitle")}</h1>
        <p className="muted">{t("app.tagline")}</p>
        <FeedbackForm
          submitFn={submitFeedback}
          onSubmitted={(r) =>
            navigate("/feedback/confirmation", { state: { code: r.tracking_code } })
          }
        />
      </div>
    </div>
  );
}
