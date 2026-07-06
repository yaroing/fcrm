import { useTranslation } from "react-i18next";
import { changeLanguage } from "@/i18n";

export default function LanguageSwitcher() {
  const { i18n } = useTranslation();
  const langs = ["fr", "en"];
  return (
    <span className="lang-switch">
      {langs.map((l) => (
        <button
          key={l}
          className={i18n.language === l ? "active" : ""}
          onClick={() => changeLanguage(l)}
          aria-label={`Langue ${l}`}
        >
          {l.toUpperCase()}
        </button>
      ))}
    </span>
  );
}
