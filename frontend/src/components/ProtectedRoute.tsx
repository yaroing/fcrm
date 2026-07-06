import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "@/hooks/useAuth";
import { landingFor } from "@/utils/landing";
import type { Role } from "@/types";

/**
 * Garde de route côté client : redirige vers le login si non connecté, et
 * vers le tableau de bord si le rôle n'est pas autorisé.
 *
 * RAPPEL SÉCURITÉ : ce contrôle est une commodité UX. L'autorisation réelle
 * est TOUJOURS vérifiée côté serveur (permissions DRF + filtrage queryset).
 */
export default function ProtectedRoute({ roles }: { roles?: Role[] }) {
  const { user, loading } = useAuth();

  if (loading) return <div className="container">…</div>;
  if (!user) return <Navigate to="/admin/login" replace />;
  if (roles && !roles.includes(user.role)) {
    return <Navigate to={landingFor(user.role)} replace />;
  }
  return <Outlet />;
}
