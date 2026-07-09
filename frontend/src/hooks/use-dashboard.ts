"use client";

import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { DashboardSummary, SearchResponse } from "@/types";

export function useDashboardSummary() {
  return useQuery<DashboardSummary>({
    queryKey: ["dashboard-summary"],
    queryFn: async () => {
      const { data } = await apiClient.get("/dashboard/summary");
      return data;
    },
    refetchInterval: 15_000,
  });
}

export function useSearch(query: string, mode: "fulltext" | "semantic") {
  return useQuery<SearchResponse>({
    queryKey: ["search", query, mode],
    queryFn: async () => {
      const { data } = await apiClient.get("/search", { params: { q: query, mode } });
      return data;
    },
    enabled: query.trim().length > 0,
  });
}
