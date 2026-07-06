import { useTranslation } from "react-i18next";
import CrudTable from "@/components/CrudTable";
import { usersApi, type UserRow } from "@/services/config";

const ROLES = ["ADMIN", "SUPERVISEUR", "GESTIONNAIRE", "AGENT_TERRAIN", "PSEA_FOCAL_POINT"];

export default function UsersPage() {
  const { t } = useTranslation();
  return (
    <CrudTable<UserRow>
      title={t("config.users")}
      api={usersApi}
      fields={[
        { name: "username", label: "Identifiant", required: true },
        { name: "email", label: "Email" },
        {
          name: "role", label: "Rôle", type: "select", required: true,
          options: ROLES.map((r) => ({ value: r, label: t(`role.${r}`) })),
        },
        { name: "password", label: "Mot de passe", hideInTable: true },
        { name: "is_active", label: t("config.active"), type: "checkbox" },
      ]}
    />
  );
}
