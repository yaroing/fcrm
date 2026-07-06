import { useState } from "react";
import { useTranslation } from "react-i18next";
import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { useAuth } from "@/hooks/useAuth";
import { landingFor } from "@/utils/landing";
import Icon from "@/components/Icon";

interface LoginForm {
  username: string;
  password: string;
}

export default function LoginPage() {
  const { t } = useTranslation();
  const { login } = useAuth();
  const navigate = useNavigate();
  const { register, handleSubmit, formState } = useForm<LoginForm>();
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(data: LoginForm) {
    setError(null);
    try {
      const user = await login(data.username, data.password);
      navigate(landingFor(user.role));
    } catch {
      setError(t("login.error"));
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="brand">
          <span className="brand__logo"><Icon name="heart" size={28} /></span>
          <span className="brand__name">{t("app.name")}</span>
          <span className="brand__sub">{t("login.title")}</span>
        </div>
        <form onSubmit={handleSubmit(onSubmit)}>
          <div className="field">
            <label htmlFor="username">{t("login.username")}</label>
            <input id="username" autoFocus {...register("username", { required: true })} />
          </div>
          <div className="field">
            <label htmlFor="password">{t("login.password")}</label>
            <input id="password" type="password" {...register("password", { required: true })} />
          </div>
          {error && <p className="error">{error}</p>}
          <button className="btn btn--block" type="submit" disabled={formState.isSubmitting}>
            {t("login.submit")}
          </button>
        </form>
      </div>
    </div>
  );
}
