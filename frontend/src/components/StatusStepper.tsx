import { useTranslation } from "react-i18next";
import type { Status } from "@/types";

// Étapes principales du cycle de vie (la réouverture est un cas particulier).
const STEPS: Status[] = ["RECU", "EN_ANALYSE", "ASSIGNE", "TRAITE", "CLOTURE"];

export default function StatusStepper({ status }: { status: Status }) {
  const { t } = useTranslation();
  const currentIndex =
    status === "ROUVERT" ? 1 : Math.max(0, STEPS.indexOf(status));

  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", margin: "0.5rem 0" }}>
      {STEPS.map((step, i) => {
        const done = i <= currentIndex;
        return (
          <span
            key={step}
            className={`badge badge--${done ? step : "RECU"}`}
            style={{ opacity: done ? 1 : 0.35 }}
          >
            {done && i < currentIndex ? "✓ " : ""}
            {t(`status.${step}`)}
          </span>
        );
      })}
    </div>
  );
}
