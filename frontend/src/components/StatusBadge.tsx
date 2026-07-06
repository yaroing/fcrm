import { useTranslation } from "react-i18next";
import type { Status } from "@/types";

export default function StatusBadge({ status }: { status: Status }) {
  const { t } = useTranslation();
  return (
    <span className={`badge badge--${status}`}>
      <span className="dot" />
      {t(`status.${status}`)}
    </span>
  );
}
