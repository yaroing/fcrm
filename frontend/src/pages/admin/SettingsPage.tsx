import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import Icon from "@/components/Icon";

export default function SettingsPage() {
  const { t } = useTranslation();
  const tiles = [
    { to: "/admin/users", icon: "users", label: t("config.users"), desc: t("config.usersDesc") },
    { to: "/admin/programs", icon: "folder", label: t("config.programs"), desc: t("config.programsDesc") },
    { to: "/admin/locations", icon: "pin", label: t("config.locations"), desc: t("config.locationsDesc") },
    { to: "/admin/sla", icon: "clock", label: t("config.sla"), desc: t("config.slaDesc") },
    { to: "/admin/keywords", icon: "tag", label: t("config.keywords"), desc: t("config.keywordsDesc") },
  ];
  return (
    <div className="stack">
      <div className="page-head"><h1>{t("config.title")}</h1></div>
      <div className="settings-grid">
        {tiles.map((tile) => (
          <Link key={tile.to} to={tile.to} className="settings-tile">
            <span className="settings-tile__icon"><Icon name={tile.icon} /></span>
            <span>
              <span className="settings-tile__title">{tile.label}</span>
              <span className="settings-tile__desc">{tile.desc}</span>
            </span>
          </Link>
        ))}
      </div>
    </div>
  );
}
