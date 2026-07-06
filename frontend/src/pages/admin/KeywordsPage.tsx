import { useTranslation } from "react-i18next";
import CrudTable from "@/components/CrudTable";
import { keywordsApi, type KeywordRow } from "@/services/config";

const TYPES = ["PLAINTE", "QUESTION", "SUGGESTION", "APPRECIATION"];

export default function KeywordsPage() {
  const { t } = useTranslation();
  return (
    <CrudTable<KeywordRow>
      title={t("config.keywords")}
      api={keywordsApi}
      fields={[
        { name: "keyword", label: "Mot-clé", required: true },
        {
          name: "language", label: "Langue", type: "select",
          options: [
            { value: "fr", label: "FR" },
            { value: "en", label: "EN" },
            { value: "ha", label: "HA" },
          ],
        },
        {
          name: "category", label: "Catégorie", type: "select",
          options: TYPES.map((v) => ({ value: v, label: t(`type.${v}`) })),
        },
        { name: "is_sensitive", label: "Sensible", type: "checkbox" },
        { name: "is_active", label: t("config.active"), type: "checkbox" },
      ]}
    />
  );
}
