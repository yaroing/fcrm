import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import fr from "./fr.json";
import en from "./en.json";

// Hausa (ha) sera ajouté via ha.json sans modification du code.
i18n.use(initReactI18next).init({
  resources: {
    fr: { translation: fr },
    en: { translation: en },
  },
  lng: localStorage.getItem("fcrm_lang") ?? "fr",
  fallbackLng: "fr",
  interpolation: { escapeValue: false },
});

export function changeLanguage(lng: string) {
  localStorage.setItem("fcrm_lang", lng);
  i18n.changeLanguage(lng);
  document.documentElement.lang = lng; // accessibilité : langue du document
}

// Synchronise l'attribut lang au chargement.
document.documentElement.lang = i18n.language;

export default i18n;
