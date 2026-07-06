import { api, tokenStore } from "./api";
import type { FeedbackType, Status } from "@/types";

export type SlaState = "on_time" | "overdue" | "closed";

export interface FeedbackListItem {
  id: string;
  tracking_code: string;
  feedback_type: FeedbackType;
  status: Status;
  priority: string;
  program: string | null;
  location: string | null;
  assigned_to: string | null;
  sla_state: SlaState;
  received_at: string;
  due_at: string | null;
  closed_at: string | null;
}

export interface CaseActionItem {
  id: string;
  action_type: string;
  actor: string | null;
  old_status: string;
  new_status: string;
  description: string;
  created_at: string;
}

export interface SubmitterInfo {
  is_anonymous: boolean;
  consent_given: boolean;
  preferred_language: string;
  has_contact: boolean;
  name: string | null;
  phone: string | null;
  email: string | null;
}

export interface ReferralItem {
  id: string;
  service_name: string;
  contact: string | null;
  notes: string;
  consent_documented: boolean;
  referred_by: string | null;
  created_at: string;
}

export interface AttachmentItem {
  id: string;
  filename: string;
  content_type: string;
  size: number;
  created_at: string;
}

export interface FeedbackDetail extends FeedbackListItem {
  channel: string;
  category: string;
  message: string;
  language: string;
  is_sensitive: boolean;
  sensitive_reason: string;
  created_by: string | null;
  submitter: SubmitterInfo | null;
  response: { content: string; sent_via: string; sent_at: string | null } | null;
  actions: CaseActionItem[];
  referrals: ReferralItem[];
  attachments: AttachmentItem[];
}

const ADMIN_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

/** Télécharge une pièce jointe via l'endpoint contrôlé (auth + isolation). */
export async function downloadAttachment(
  feedbackId: string,
  att: AttachmentItem,
  scope: "admin" | "psea" = "admin",
) {
  const path =
    scope === "psea"
      ? `${ADMIN_BASE}/feedbacks/psea/${feedbackId}/attachments/${att.id}/download/`
      : `${ADMIN_BASE}/admin/feedbacks/${feedbackId}/attachments/${att.id}/download/`;
  const resp = await fetch(path, { headers: { Authorization: `Bearer ${tokenStore.access}` } });
  if (!resp.ok) throw new Error("download failed");
  const blob = await resp.blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = att.filename;
  link.click();
  URL.revokeObjectURL(link.href);
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface FeedbackFilters {
  status?: string;
  feedback_type?: string;
  program?: string;
  page?: number;
  search?: string;
  ordering?: string;
}

export async function listFeedbacks(filters: FeedbackFilters = {}) {
  const params = Object.fromEntries(
    Object.entries(filters).filter(([, v]) => v !== "" && v != null),
  );
  const { data } = await api.get<Paginated<FeedbackListItem>>("/admin/feedbacks/", {
    params,
  });
  return data;
}

export async function getFeedback(id: string) {
  const { data } = await api.get<FeedbackDetail>(`/admin/feedbacks/${id}/`);
  return data;
}

export async function transitionFeedback(id: string, status: Status, note = "") {
  const { data } = await api.post<FeedbackDetail>(
    `/admin/feedbacks/${id}/transition/`,
    { status, note },
  );
  return data;
}

export async function assignFeedback(id: string, userId: string) {
  const { data } = await api.post<FeedbackDetail>(`/admin/feedbacks/${id}/assign/`, {
    user_id: userId,
  });
  return data;
}

export async function respondFeedback(id: string, content: string) {
  const { data } = await api.post<FeedbackDetail>(`/admin/feedbacks/${id}/respond/`, {
    content,
  });
  return data;
}

export async function closeFeedback(id: string, responseContent: string) {
  const { data } = await api.post<FeedbackDetail>(`/admin/feedbacks/${id}/close/`, {
    response_content: responseContent,
  });
  return data;
}

export async function reopenFeedback(id: string, note = "") {
  const { data } = await api.post<FeedbackDetail>(`/admin/feedbacks/${id}/reopen/`, {
    note,
  });
  return data;
}

export interface Assignee {
  id: string;
  username: string;
  role: string;
}

export async function listAssignees() {
  const { data } = await api.get<Assignee[]>("/admin/feedbacks/assignees/");
  return data;
}

export interface ReferPayload {
  service_name: string;
  contact?: string;
  notes?: string;
  consent_documented?: boolean;
}

export async function referFeedback(id: string, payload: ReferPayload) {
  const { data } = await api.post<FeedbackDetail>(`/admin/feedbacks/${id}/refer/`, payload);
  return data;
}

export interface ResponseTemplate {
  id: string;
  name: string;
  feedback_type: string;
  language: string;
  content: string;
}

export async function listResponseTemplates() {
  const { data } = await api.get<ResponseTemplate[]>("/response-templates/");
  return data;
}
