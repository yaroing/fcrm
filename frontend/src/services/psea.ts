import { api } from "./api";
import type { FeedbackDetail, FeedbackListItem, Paginated } from "./admin";

export async function listPsea(page = 1) {
  const { data } = await api.get<Paginated<FeedbackListItem>>("/feedbacks/psea/", {
    params: { page },
  });
  return data;
}

export async function getPsea(id: string) {
  const { data } = await api.get<FeedbackDetail>(`/feedbacks/psea/${id}/`);
  return data;
}

export async function confirmPsea(id: string) {
  const { data } = await api.post<FeedbackDetail>(`/feedbacks/psea/${id}/confirm/`, {});
  return data;
}

export async function reclassifyPsea(id: string, reason = "") {
  const { data } = await api.post<FeedbackDetail>(`/feedbacks/psea/${id}/reclassify/`, {
    reason,
  });
  return data;
}

export async function addPseaNote(id: string, note: string) {
  const { data } = await api.post<FeedbackDetail>(`/feedbacks/psea/${id}/note/`, {
    note,
  });
  return data;
}

export async function closePsea(id: string, note = "") {
  const { data } = await api.post<FeedbackDetail>(`/feedbacks/psea/${id}/close/`, {
    note,
  });
  return data;
}
