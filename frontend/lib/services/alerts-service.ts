import { apiClient } from "@/lib/api-client";
import type {
  Alert,
  AlertCreateInput,
  AlertListParams,
  AlertUpdateInput,
  TriggerEvent,
} from "@/types/alert";
import type { ApiPaginatedEnvelope, ApiSuccessEnvelope } from "@/types/api";

function buildParams(params: AlertListParams): Record<string, string | number> {
  const query: Record<string, string | number> = {};
  if (params.status) query.status = params.status;
  if (params.asset_symbol) query.asset_symbol = params.asset_symbol;
  if (params.sort) query.sort = params.sort;
  if (params.page) query.page = params.page;
  if (params.page_size) query.page_size = params.page_size;
  return query;
}

export const alertsService = {
  async list(params: AlertListParams): Promise<ApiPaginatedEnvelope<Alert>> {
    const response = await apiClient.get<ApiPaginatedEnvelope<Alert>>("/proxy/alerts", {
      params: buildParams(params),
    });
    return response.data;
  },

  async get(id: string): Promise<Alert> {
    const response = await apiClient.get<ApiSuccessEnvelope<Alert>>(`/proxy/alerts/${id}`);
    return response.data.data;
  },

  async create(input: AlertCreateInput): Promise<Alert> {
    const response = await apiClient.post<ApiSuccessEnvelope<Alert>>("/proxy/alerts", input);
    return response.data.data;
  },

  async update(id: string, input: AlertUpdateInput): Promise<Alert> {
    const response = await apiClient.patch<ApiSuccessEnvelope<Alert>>(
      `/proxy/alerts/${id}`,
      input,
    );
    return response.data.data;
  },

  async cancel(id: string): Promise<void> {
    await apiClient.delete(`/proxy/alerts/${id}`);
  },

  async events(id: string): Promise<TriggerEvent[]> {
    const response = await apiClient.get<ApiSuccessEnvelope<TriggerEvent[]>>(
      `/proxy/alerts/${id}/events`,
    );
    return response.data.data;
  },
};