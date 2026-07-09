"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiClient } from "@/lib/api-client";
import type { AdminUser, ReviewQueueItem, Role } from "@/types";

export function useAdminUsers() {
  return useQuery<AdminUser[]>({
    queryKey: ["admin-users"],
    queryFn: async () => (await apiClient.get("/admin/users")).data,
  });
}

export function useUpdateUserRole() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ userId, role }: { userId: string; role: Role }) =>
      (await apiClient.patch(`/admin/users/${userId}/role`, { role })).data,
    onSuccess: () => {
      toast.success("Role updated.");
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: () => toast.error("Could not update role."),
  });
}

export function useUpdateUserStatus() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ userId, isActive }: { userId: string; isActive: boolean }) =>
      (await apiClient.patch(`/admin/users/${userId}/status`, { is_active: isActive })).data,
    onSuccess: () => {
      toast.success("Status updated.");
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: () => toast.error("Could not update status."),
  });
}

export function useReviewQueue() {
  return useQuery<{ items: ReviewQueueItem[]; total: number }>({
    queryKey: ["review-queue"],
    queryFn: async () => (await apiClient.get("/admin/review-queue")).data,
  });
}

export function useSubmitReviewDecision() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ extractionId, approved }: { extractionId: string; approved: boolean }) =>
      apiClient.post(`/admin/review-queue/${extractionId}/decision`, { approved }),
    onSuccess: () => {
      toast.success("Review decision recorded.");
      queryClient.invalidateQueries({ queryKey: ["review-queue"] });
    },
    onError: () => toast.error("Could not submit decision."),
  });
}
