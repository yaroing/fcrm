import { Link, Outlet } from "react-router-dom";
import { useTranslation } from "react-i18next";
import Icon from "./Icon";
import LanguageSwitcher from "./LanguageSwitcher";

export default function PublicLayout() {
  const { t } = useTranslation();
  return (
    <>
      <a href="#main" className="skip-link">{t("a11y.skipToContent")}</a>
      <header className="public-header">
        <Link to="/" className="public-header__brand">
          <span className="sidebar__logo" style={{ width: 32, height: 32 }}>
            <Icon name="heart" />
          </span>
          {t("app.name")}
        </Link>
        <nav>
          <Link to="/feedback/new">{t("nav.newFeedback")}</Link>
          <Link to="/feedback/track">{t("nav.track")}</Link>
          <Link className="btn btn--ghost btn--sm" to="/admin/login">
            {t("nav.admin")}
          </Link>
          <LanguageSwitcher />
        </nav>
      </header>
      <main id="main" tabIndex={-1}>
        <Outlet />
      </main>
    </>
  );
}
