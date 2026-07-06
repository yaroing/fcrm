import { useTranslation } from "react-i18next";
import CrudTable from "@/components/CrudTable";
import { locationsApi, type LocationRow } from "@/services/config";

export default function LocationsPage() {
  const { t } = useTranslation();
  return (
    <CrudTable<LocationRow>
      title={t("config.locations")}
      api={locationsApi}
      fields={[
        { name: "name", label: "Nom", required: true },
        {
          name: "level",
          label: "Niveau",
          type: "select",
          options: [
            { value: "COUNTRY", label: "Pays" },
            { value: "REGION", label: "Région" },
            { value: "DISTRICT", label: "District" },
            { value: "SITE", label: "Site / Camp" },
          ],
        },
        { name: "is_active", label: t("config.active"), type: "checkbox" },
      ]}
    />
  );
}
