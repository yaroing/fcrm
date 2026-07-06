import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslation } from "react-i18next";
import {
  listPublicPrograms,
  type PublicProgram,
  type SubmitPayload,
  type SubmitResult,
} from "@/services/feedback";
import type { FeedbackType } from "@/types";

const TYPES: FeedbackType[] = ["PLAINTE", "QUESTION", "SUGGESTION", "APPRECIATION"];

interface FormValues {
  feedback_type: FeedbackType;
  program: string;
  message: string;
  is_anonymous: "yes" | "no";
  name: string;
  phone: string;
  email: string;
  consent_given: boolean;
}

export default function FeedbackForm({
  submitFn,
  onSubmitted,
}: {
  submitFn: (p: SubmitPayload, file?: File) => Promise<SubmitResult>;
  onSubmitted: (r: SubmitResult) => void;
}) {
  const { t, i18n } = useTranslation();
  const [programs, setPrograms] = useState<PublicProgram[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);

  const { register, handleSubmit, watch, formState } = useForm<FormValues>({
    defaultValues: {
      feedback_type: "PLAINTE",
      program: "",
      message: "",
      is_anonymous: "yes",
      consent_given: false,
    },
  });
  const anonymous = watch("is_anonymous") === "yes";
  const selectedType = watch("feedback_type");

  useEffect(() => {
    listPublicPrograms().then(setPrograms).catch(() => setPrograms([]));
  }, []);

  async function onSubmit(values: FormValues) {
    setServerError(null);
    const isAnon = values.is_anonymous === "yes";
    const payload: SubmitPayload = {
      feedback_type: values.feedback_type,
      program: values.program || null,
      message: values.message,
      language: i18n.language,
      is_anonymous: isAnon,
      name: isAnon ? "" : values.name,
      phone: isAnon ? "" : values.phone,
      email: isAnon ? "" : values.email,
      consent_given: !isAnon && values.consent_given,
    };
    try {
      onSubmitted(await submitFn(payload, file ?? undefined));
    } catch (e: unknown) {
      const data = (e as { response?: { data?: Record<string, string[]> } })?.response?.data;
      const detail =
        data?.consent_given?.[0] ?? data?.attachment?.[0] ?? t("form.errorGeneric");
      setServerError(detail);
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <div className="field">
        <label>1. {t("form.typeLabel")}</label>
        <div className="option-cards">
          {TYPES.map((tp) => (
            <label key={tp} className={`option-card${selectedType === tp ? " is-selected" : ""}`}>
              <input type="radio" value={tp} {...register("feedback_type")} />
              {t(`type.${tp}`)}
            </label>
          ))}
        </div>
      </div>

      <div className="field">
        <label htmlFor="program">2. {t("form.programLabel")}</label>
        <select id="program" {...register("program")}>
          <option value="">{t("form.programNone")}</option>
          {programs.map((p) => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>
      </div>

      <div className="field">
        <label htmlFor="message">3. {t("form.messageLabel")} *</label>
        <textarea id="message" rows={6} {...register("message", { required: true })} />
        <small className="muted">{t("form.messageHelp")}</small>
        {formState.errors.message && <p className="error">{t("form.required")}</p>}
      </div>

      <div className="field">
        <label>4. {t("form.anonymityLabel")}</label>
        <div className="option-cards" style={{ gridTemplateColumns: "1fr 1fr" }}>
          <label className={`option-card${anonymous ? " is-selected" : ""}`}>
            <input type="radio" value="yes" {...register("is_anonymous")} />
            {t("form.anonymousYes")}
          </label>
          <label className={`option-card${!anonymous ? " is-selected" : ""}`}>
            <input type="radio" value="no" {...register("is_anonymous")} />
            {t("form.anonymousNo")}
          </label>
        </div>
      </div>

      {!anonymous && (
        <div className="card" style={{ background: "var(--c-surface-2)", marginBottom: "var(--sp-4)" }}>
          <div className="row" style={{ gap: "var(--sp-3)" }}>
            <div className="field" style={{ flex: 1, minWidth: 120, marginBottom: 0 }}>
              <label htmlFor="name">{t("form.name")}</label>
              <input id="name" {...register("name")} />
            </div>
            <div className="field" style={{ flex: 1, minWidth: 120, marginBottom: 0 }}>
              <label htmlFor="phone">{t("form.phone")}</label>
              <input id="phone" {...register("phone")} />
            </div>
          </div>
          <div className="field" style={{ marginTop: "var(--sp-3)", marginBottom: "var(--sp-3)" }}>
            <label htmlFor="email">{t("form.email")}</label>
            <input id="email" type="email" {...register("email")} />
          </div>
          <label className="consent">
            <input type="checkbox" {...register("consent_given")} />
            <span>{t("form.consent")}</span>
          </label>
        </div>
      )}

      <div className="field">
        <label htmlFor="attachment">{t("form.attachment")}</label>
        <input
          id="attachment"
          type="file"
          accept="image/*,application/pdf"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
        />
        <small className="muted">{t("form.attachmentHelp")}</small>
      </div>

      {serverError && <p className="error">{serverError}</p>}

      <button className="btn btn--block" type="submit" disabled={formState.isSubmitting}>
        {formState.isSubmitting ? t("form.sending") : t("form.submit")}
      </button>
    </form>
  );
}
