import { api } from "./client";
import type { TaskDetail, TaskListResponse, TaskStatsResponse } from "./types";

export interface TaskListParams {
  status?: string;
  task_type?: string;
  namespace?: string;
  id?: string;
  name?: string;
  enqueued_from?: string;
  enqueued_to?: string;
  page?: number;
  page_size?: number;
}

export const tasksApi = {
  list(params?: TaskListParams, signal?: AbortSignal) {
    return api.get<TaskListResponse>("/tasks/", {
      params: params as
        | Record<string, string | number | boolean | null | undefined>
        | undefined,
      signal,
    });
  },

  stats(namespace?: string, signal?: AbortSignal) {
    return api.get<TaskStatsResponse>("/tasks/~stats/", {
      params: namespace ? { namespace } : undefined,
      signal,
    });
  },

  get(taskId: string, signal?: AbortSignal) {
    return api.get<TaskDetail>(`/tasks/${encodeURIComponent(taskId)}`, {
      signal,
    });
  },

  cancel(taskId: string) {
    return api.post<void>(`/tasks/${encodeURIComponent(taskId)}/~cancel/`);
  },

  retry(taskId: string) {
    return api.post<TaskDetail>(`/tasks/${encodeURIComponent(taskId)}/~retry/`);
  },
};
