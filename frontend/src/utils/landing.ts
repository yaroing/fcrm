import type { Role } from "@/types";

/** Page d'accueil par défaut selon le rôle (évite d'atterrir sur une page interdite). */
export function landingFor(role: Role): string {
  switch (role) {
    case "ADMIN":
    case "SUPERVISEUR":
      return "/admin/dashboard";
    case "GESTIONNAIRE":
      return "/admin/feedbacks";
    case "PSEA_FOCAL_POINT":
      return "/admin/psea";
    case "AGENT_TERRAIN":
      return "/admin/intake";
    default:
      return "/admin/feedbacks";
  }
}
