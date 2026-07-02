"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { adminService } from "@/lib/services/admin-service";
import type { AlertListParams } from "@/types/alert";
import { ApiError } from "@/types/api";

export function useAdminStats() {
  return useQuery({
    queryKey: ["admin", "stats"],
    queryFn: adminService.stats,
    refetchInterval: 30_000,
  });
}

export function useAdminUsers(page: number, pageSize = 20) {
  return useQuery({
    queryKey: ["admin", "users", page, pageSize],
    queryFn: () => adminService.listUsers(page, pageSize),
    placeholderData: (previousData) => previousData,
  });
}

export function useAdminAlerts(params: AlertListParams) {
  return useQuery({
    queryKey: ["admin", "alerts", params],
    queryFn: () => adminService.listAllAlerts(params),
    placeholderData: (previousData) => previousData,
  });
}

export function useDeactivateUser() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: string) => adminService.deactivateUser(id),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["admin", "users"] });
      toast.success("User deactivated.");
    },
    onError: (error) => {
      const message = error instanceof ApiError ? error.message : "Could not deactivate user.";
      toast.error(message);
    },
  });
}