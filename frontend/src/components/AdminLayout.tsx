import { useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "@/hooks/useAuth";
import { BreadcrumbProvider, useBreadcrumb } from "@/hooks/useBreadcrumb";
import { landingFor } from "@/utils/landing";
import Icon from "./Icon";
import LanguageSwitcher from "./LanguageSwitcher";

interface NavDef {
  to: string;
  icon: string;
  labelKey: string;
  roles?: string[];
}

const MAIN_NAV: NavDef[] = [
  { to: "/admin/dashboard", icon: "dashboard", labelKey: "nav.dashboard", roles: ["SUPERVISEUR", "ADMIN"] },
  { to: "/admin/feedbacks", icon: "feedbacks", labelKey: "nav.feedbacks", roles: ["GESTIONNAIRE", "SUPERVISEUR", "ADMIN"] },
  { to: "/admin/intake", icon: "intake", labelKey: "nav.intake", roles: ["AGENT_TERRAIN", "GESTIONNAIRE", "SUPERVISEUR", "ADMIN"] },
  { to: "/admin/psea", icon: "psea", labelKey: "nav.psea", roles: ["PSEA_FOCAL_POINT", "ADMIN"] },
];

const ADMIN_NAV: NavDef[] = [
  { to: "/admin/users", icon: "users", labelKey: "config.users", roles: ["ADMIN"] },
  { to: "/admin/settings", icon: "settings", labelKey: "config.title", roles: ["ADMIN"] },
];

// Libellés de fil d'Ariane par segment de route.
const CRUMB: Record<string, string> = {
  dashboard: "nav.dashboard",
  feedbacks: "nav.feedbacks",
  intake: "nav.intake",
  psea: "nav.psea",
  users: "config.users",
  settings: "config.title",
  programs: "config.programs",
  locations: "config.locations",
  sla: "config.sla",
  keywords: "config.keywords",
};

function AdminLayoutInner() {
  const { t } = useTranslation();
  const { user, logout } = useAuth();
  const { extra } = useBreadcrumb();
  const navigate = useNavigate();
  const location = useLocation();
  const [open, setOpen] = useState(false);

  async function handleLogout() {
    await logout();
    navigate("/admin/login");
  }

  function visible(item: NavDef) {
    return !item.roles || (user && item.roles.includes(user.role));
  }

  const renderNav = (items: NavDef[]) =>
    items.filter(visible).map((item) => (
      <NavLink
        key={item.to}
        to={item.to}
        className={({ isActive }) => `nav-item${isActive ? " is-active" : ""}`}
        onClick={() => setOpen(false)}
      >
        <Icon name={item.icon} />
        {t(item.labelKey)}
      </NavLink>
    ));

  // Fil d'Ariane à partir du chemin
  const segments = location.pathname.split("/").filter((s) => s && s !== "admin");
  const crumbs = segments
    .filter((s) => CRUMB[s])
    .map((s) => t(CRUMB[s]));
  if (extra) crumbs.push(extra); // niveau supplémentaire défini par la page (ex. code)

  const showAdminSection = ADMIN_NAV.some(visible);

  return (
    <div className="app-shell">
      <a href="#main" className="skip-link">{t("a11y.skipToContent")}</a>
      {open && <div className="scrim" onClick={() => setOpen(false)} />}
      <aside className={`sidebar${open ? " is-open" : ""}`}>
        <Link to={landingFor(user!.role)} className="sidebar__brand">
          <span className="sidebar__logo"><Icon name="heart" /></span>
          FCRM
        </Link>
        <nav className="sidebar__nav">
          {renderNav(MAIN_NAV)}
          {showAdminSection && (
            <>
              <div className="sidebar__section">{t("config.title")}</div>
              {renderNav(ADMIN_NAV)}
            </>
          )}
        </nav>
        <div className="sidebar__footer">
          <div className="sidebar__user">
            <strong>{user?.username}</strong>
            {user && t(`role.${user.role}`)}
          </div>
          <button className="sidebar__logout" onClick={handleLogout}>
            <Icon name="logout" /> {t("nav.logout")}
          </button>
        </div>
      </aside>

      <div className="main">
        <header className="topbar">
          <div className="breadcrumb">
            <button className="burger" onClick={() => setOpen(true)} aria-label="Menu">
              <Icon name="menu" />
            </button>
            <Link to={landingFor(user!.role)}>FCRM</Link>
            {crumbs.map((c, i) => (
              <span key={i} className="row" style={{ gap: 8 }}>
                <span className="sep">/</span>
                <span className={i === crumbs.length - 1 ? "current" : ""}>{c}</span>
              </span>
            ))}
          </div>
          <LanguageSwitcher />
        </header>
        <div className="main-content" id="main" tabIndex={-1}>
          <Outlet />
        </div>
      </div>
    </div>
  );
}

export default function AdminLayout() {
  return (
    <BreadcrumbProvider>
      <AdminLayoutInner />
    </BreadcrumbProvider>
  );
}
