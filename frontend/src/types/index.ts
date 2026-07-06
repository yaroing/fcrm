// Types partagés alignés sur l'API backend.

export type Role =
  | "ADMIN"
  | "SUPERVISEUR"
  | "GESTIONNAIRE"
  | "AGENT_TERRAIN"
  | "PSEA_FOCAL_POINT";

export type Status =
  | "RECU"
  | "EN_ANALYSE"
  | "ASSIGNE"
  | "TRAITE"
  | "CLOTURE"
  | "ROUVERT";

export type FeedbackType = "PLAINTE" | "QUESTION" | "SUGGESTION" | "APPRECIATION";

export type Channel = "WEB" | "SMS" | "AGENT" | "MESSAGING_SIMULATED";

export interface Organization {
  id: string;
  name: string;
  slug: string;
  is_active: boolean;
}

export interface User {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: Role;
  phone: string;
  organization: Organization | null;
  is_active: boolean;
  can_access_psea: boolean;
}

export interface TokenPair {
  access: string;
  refresh: string;
}
