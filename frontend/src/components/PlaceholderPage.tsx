import { useTranslation } from "react-i18next";

/** Page d'attente pour les écrans développés aux sprints suivants. */
export default function PlaceholderPage({
  title,
  sprint,
}: {
  title: string;
  sprint?: string;
}) {
  const { t } = useTranslation();
  return (
    <div className="card">
      <h2>{title}</h2>
      <p className="muted">{t("common.placeholderPage")}</p>
      {sprint && <p className="muted">À venir : {sprint}.</p>}
    </div>
  );
}
