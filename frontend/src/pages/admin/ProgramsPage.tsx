import { useTranslation } from "react-i18next";
import CrudTable from "@/components/CrudTable";
import { programsApi, type ProgramRow } from "@/services/config";

export default function ProgramsPage() {
  const { t } = useTranslation();
  return (
    <CrudTable<ProgramRow>
      title={t("config.programs")}
      api={programsApi}
      fields={[
        { name: "name", label: "Nom", required: true },
        { name: "description", label: "Description" },
        { name: "sla_standard_hours", label: "SLA std (h)", type: "number" },
        { name: "sla_urgent_hours", label: "SLA urgent (h)", type: "number" },
        { name: "is_active", label: t("config.active"), type: "checkbox" },
      ]}
    />
  );
}
