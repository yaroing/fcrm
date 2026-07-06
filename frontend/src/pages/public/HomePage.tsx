import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import Icon from "@/components/Icon";

function HeroArt() {
  // Illustration décorative (SVG inline, léger) : bulles de dialogue + check.
  return (
    <svg viewBox="0 0 380 300" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <rect x="40" y="40" width="220" height="140" rx="18" fill="#ffffff" />
      <rect x="64" y="72" width="150" height="14" rx="7" fill="#cfe0f0" />
      <rect x="64" y="100" width="120" height="12" rx="6" fill="#e2ecf6" />
      <rect x="64" y="124" width="170" height="12" rx="6" fill="#e2ecf6" />
      <path d="M80 180 L80 210 L110 180 Z" fill="#ffffff" />
      <rect x="180" y="120" width="150" height="110" rx="18" fill="#0f8a8a" />
      <circle cx="255" cy="175" r="34" fill="#ffffff" />
      <path d="M240 175 l10 10 l20 -22" stroke="#0f8a8a" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" fill="none" />
      <path d="M300 230 L300 258 L272 230 Z" fill="#0f8a8a" />
      <circle cx="320" cy="60" r="10" fill="#ffffff" opacity="0.5" />
      <circle cx="50" cy="240" r="7" fill="#ffffff" opacity="0.4" />
    </svg>
  );
}

const CHANNELS = [
  { icon: "message", t: "chWebTitle", d: "chWebDesc" },
  { icon: "send", t: "chSmsTitle", d: "chSmsDesc" },
  { icon: "feedbacks", t: "chMsgTitle", d: "chMsgDesc" },
  { icon: "users", t: "chAgentTitle", d: "chAgentDesc" },
];

const STEPS = [
  { t: "step1Title", d: "step1Desc" },
  { t: "step2Title", d: "step2Desc" },
  { t: "step3Title", d: "step3Desc" },
  { t: "step4Title", d: "step4Desc" },
];

const BENEFITS = [
  { icon: "heart", t: "benefit1Title", d: "benefit1Desc" },
  { icon: "psea", t: "benefit2Title", d: "benefit2Desc" },
  { icon: "check", t: "benefit3Title", d: "benefit3Desc" },
];

export default function HomePage() {
  const { t } = useTranslation();
  return (
    <>
      {/* Hero */}
      <section className="hero">
        <div className="hero__inner">
          <div>
            <span className="eyebrow" style={{ color: "#9fe3e3" }}>{t("home.heroEyebrow")}</span>
            <h1 className="hero__title">{t("home.heroTitle")}</h1>
            <p className="hero__sub">{t("home.heroSub")}</p>
            <div className="hero__actions">
              <Link className="btn btn--hero" to="/feedback/new">
                <Icon name="send" /> {t("home.heroCta")}
              </Link>
              <Link className="btn btn--hero-ghost" to="/feedback/track">
                <Icon name="search" /> {t("home.heroTrack")}
              </Link>
            </div>
          </div>
          <div className="hero__art"><HeroArt /></div>
        </div>
      </section>

      {/* Canaux */}
      <section className="section">
        <div className="section__inner">
          <div className="section__head">
            <span className="eyebrow">{t("home.channelsEyebrow")}</span>
            <h2>{t("home.channelsTitle")}</h2>
            <p>{t("home.channelsSub")}</p>
          </div>
          <div className="channel-grid">
            {CHANNELS.map((c) => (
              <div className="channel-card" key={c.t}>
                <div className="channel-card__icon"><Icon name={c.icon} /></div>
                <h3>{t(`home.${c.t}`)}</h3>
                <p>{t(`home.${c.d}`)}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Comment ça marche */}
      <section className="section section--alt">
        <div className="section__inner">
          <div className="section__head">
            <span className="eyebrow">{t("home.howEyebrow")}</span>
            <h2>{t("home.howTitle")}</h2>
          </div>
          <div className="steps">
            {STEPS.map((s, i) => (
              <div className="step" key={s.t}>
                <div className="step__num">{i + 1}</div>
                <h3>{t(`home.${s.t}`)}</h3>
                <p>{t(`home.${s.d}`)}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pourquoi participer */}
      <section className="section">
        <div className="section__inner">
          <div className="section__head">
            <span className="eyebrow">{t("home.whyEyebrow")}</span>
            <h2>{t("home.whyTitle")}</h2>
          </div>
          <div className="benefits">
            {BENEFITS.map((b) => (
              <div className="benefit" key={b.t}>
                <div className="benefit__icon"><Icon name={b.icon} /></div>
                <div>
                  <h3>{t(`home.${b.t}`)}</h3>
                  <p>{t(`home.${b.d}`)}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA finale */}
      <section className="section" style={{ paddingTop: 0 }}>
        <div className="section__inner">
          <div className="cta-band">
            <h2>{t("home.ctaTitle")}</h2>
            <p>{t("home.ctaSub")}</p>
            <Link className="btn" to="/feedback/new" style={{ padding: "0.8rem 1.5rem", fontSize: "1.05rem" }}>
              <Icon name="send" /> {t("home.heroCta")}
            </Link>
          </div>
        </div>
      </section>

      <footer className="public-footer">
        © {new Date().getFullYear()} · {t("app.name")} — {t("home.footer")}
      </footer>
    </>
  );
}
