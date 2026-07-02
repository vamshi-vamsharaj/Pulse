import { apiClient } from "@/lib/api-client";
import type { AdminStats, AdminUser } from "@/types/admin";
import type { Alert, AlertListParams } from "@/types/alert";
import type { ApiPaginatedEnvelope, ApiSuccessEnvelope } from "@/types/api";

export const adminService = {
  async listUsers(page: number, pageSize: number): Promise<ApiPaginatedEnvelope<AdminUser>> {
    const response = await apiClient.get<ApiPaginatedEnvelope<AdminUser>>("/proxy/admin/users", {
      params: { page, page_size: pageSize },
    });
    return response.data;
  },

  async deactivateUser(id: string): Promise<AdminUser> {
    const response = await apiClient.patch<ApiSuccessEnvelope<AdminUser>>(
      `/proxy/admin/users/${id}/deactivate`,
    );
    return response.data.data;
  },

  async listAllAlerts(params: AlertListParams): Promise<ApiPaginatedEnvelope<Alert>> {
    const response = await apiClient.get<ApiPaginatedEnvelope<Alert>>("/proxy/admin/alerts", {
      params,
    });
    return response.data;
  },

  async stats(): Promise<AdminStats> {
    const response = await apiClient.get<ApiSuccessEnvelope<AdminStats>>("/proxy/admin/stats");
    return response.data.data;
  },
};