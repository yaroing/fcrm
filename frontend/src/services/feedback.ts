import { api } from "./api";
import type { FeedbackType, Status } from "@/types";

export interface PublicProgram {
  id: string;
  name: string;
}

export interface SubmitPayload {
  feedback_type?: FeedbackType;
  program?: string | null;
  message: string;
  language: string;
  is_anonymous: boolean;
  name?: string;
  phone?: string;
  email?: string;
  consent_given?: boolean;
}

export interface SubmitResult {
  tracking_code: string;
  detail: string;
}

export interface TrackResult {
  tracking_code: string;
  feedback_type: FeedbackType;
  status: Status;
  program: string | null;
  received_at: string;
  updated_at: string;
  response: { content: string; sent_at: string | null } | null;
}

export async function listPublicPrograms(): Promise<PublicProgram[]> {
  const { data } = await api.get<PublicProgram[]>("/public/programs/");
  return data;
}

function toFormData(payload: SubmitPayload, file: File): FormData {
  const fd = new FormData();
  Object.entries(payload).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") fd.append(k, String(v));
  });
  fd.append("attachment", file);
  return fd;
}

export async function submitFeedback(payload: SubmitPayload, file?: File): Promise<SubmitResult> {
  const body = file ? toFormData(payload, file) : payload;
  const { data } = await api.post<SubmitResult>("/feedbacks/", body);
  return data;
}

export async function trackFeedback(code: string): Promise<TrackResult> {
  const { data } = await api.get<TrackResult>(
    `/feedbacks/track/${encodeURIComponent(code)}/`,
  );
  return data;
}

/** Saisie agent (authentifiée). */
export async function submitAgentFeedback(payload: SubmitPayload, file?: File): Promise<SubmitResult> {
  const body = file ? toFormData(payload, file) : payload;
  const { data } = await api.post<SubmitResult>("/feedbacks/agent/", body);
  return data;
}
