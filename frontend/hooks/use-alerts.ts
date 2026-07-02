"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { alertsService } from "@/lib/services/alerts-service";
import type { AlertCreateInput, AlertListParams, AlertUpdateInput } from "@/types/alert";
import { ApiError } from "@/types/api";

const ALERTS_QUERY_KEY = "alerts" as const;

export function useAlerts(params: AlertListParams) {
  return useQuery({
    queryKey: [ALERTS_QUERY_KEY, params],
    queryFn: () => alertsService.list(params),
    placeholderData: (previousData) => previousData,
  });
}

export function useAlert(id: string) {
  return useQuery({
    queryKey: [ALERTS_QUERY_KEY, id],
    queryFn: () => alertsService.get(id),
    enabled: Boolean(id),
  });
}

export function useAlertEvents(id: string) {
  return useQuery({
    queryKey: [ALERTS_QUERY_KEY, id, "events"],
    queryFn: () => alertsService.events(id),
    enabled: Boolean(id),
    refetchInterval: 15_000,
  });
}

export function useCreateAlert() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (input: AlertCreateInput) => alertsService.create(input),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: [ALERTS_QUERY_KEY] });
      toast.success("Alert created.");
    },
    onError: (error) => {
      const message = error instanceof ApiError ? error.message : "Could not create alert.";
      toast.error(message);
    },
  });
}

export function useUpdateAlert(id: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (input: AlertUpdateInput) => alertsService.update(id, input),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: [ALERTS_QUERY_KEY] });
      toast.success("Alert updated.");
    },
    onError: (error) => {
      const message = error instanceof ApiError ? error.message : "Could not update alert.";
      toast.error(message);
    },
  });
}

export function useCancelAlert() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: string) => alertsService.cancel(id),
    onMutate: async (id: string) => {
      await queryClient.cancelQueries({ queryKey: [ALERTS_QUERY_KEY] });
      const previous = queryClient.getQueriesData({ queryKey: [ALERTS_QUERY_KEY] });
      queryClient.setQueriesData(
        { queryKey: [ALERTS_QUERY_KEY] },
        (old: { data?: Array<{ id: string }> } | undefined) => {
          if (!old?.data) return old;
          return { ...old, data: old.data.filter((alert) => alert.id !== id) };
        },
      );
      return { previous };
    },
    onError: (error, _id, context) => {
      context?.previous.forEach(([key, value]) => queryClient.setQueryData(key, value));
      const message = error instanceof ApiError ? error.message : "Could not cancel alert.";
      toast.error(message);
    },
    onSuccess: () => {
      toast.success("Alert cancelled.");
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: [ALERTS_QUERY_KEY] });
    },
  });
}