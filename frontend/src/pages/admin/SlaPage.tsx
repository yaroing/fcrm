import { useTranslation } from "react-i18next";
import CrudTable from "@/components/CrudTable";
import { slaApi, type SlaRow } from "@/services/config";

const TYPES = ["PLAINTE", "QUESTION", "SUGGESTION", "APPRECIATION"];
const PRIORITIES = ["LOW", "NORMAL", "HIGH", "CRITICAL"];

export default function SlaPage() {
  const { t } = useTranslation();
  return (
    <CrudTable<SlaRow>
      title={t("config.sla")}
      api={slaApi}
      fields={[
        {
          name: "feedback_type", label: "Type", type: "select",
          options: TYPES.map((v) => ({ value: v, label: t(`type.${v}`) })),
        },
        {
          name: "priority", label: "Priorité", type: "select",
          options: PRIORITIES.map((v) => ({ value: v, label: v })),
        },
        { name: "hours", label: "Heures", type: "number", required: true },
        { name: "is_active", label: t("config.active"), type: "checkbox" },
      ]}
    />
  );
}
