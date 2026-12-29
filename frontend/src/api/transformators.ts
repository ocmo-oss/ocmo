import { api } from "./client";
import type {
  Transformator,
  TransformatorPayload,
  TransformatorsList,
  TransformatorTestPayload,
  TransformatorTestResult,
} from "./types";

export const transformatorsApi = {
  list: (
    ns: string,
    params?: { limit?: number; offset?: number },
    signal?: AbortSignal,
  ) =>
    api.get<TransformatorsList>(`/ns/${ns}/~transformator/`, {
      params,
      signal,
    }),

  get: (ns: string, name: string, signal?: AbortSignal) =>
    api.get<Transformator>(
      `/ns/${ns}/~transformator/${encodeURIComponent(name)}`,
      { signal },
    ),

  create: (ns: string, name: string, payload: TransformatorPayload) =>
    api.post<Transformator>(
      `/ns/${ns}/~transformator/${encodeURIComponent(name)}`,
      payload,
    ),

  replace: (ns: string, name: string, payload: TransformatorPayload) =>
    api.put<Transformator>(
      `/ns/${ns}/~transformator/${encodeURIComponent(name)}`,
      payload,
    ),

  test: (ns: string, name: string, payload: TransformatorTestPayload) =>
    api.post<TransformatorTestResult>(
      `/ns/${ns}/~transformator/${encodeURIComponent(name)}/~test/`,
      payload,
    ),

  delete: (ns: string, name: string) =>
    api.delete<void>(`/ns/${ns}/~transformator/${encodeURIComponent(name)}`),
};
