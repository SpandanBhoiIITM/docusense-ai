"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { apiClient } from "@/lib/api-client";
import type { DocumentListResponse, DocumentDetail } from "@/types";

export function useDocuments(params: { status?: string; page?: number; page_size?: number } = {}) {
  return useQuery<DocumentListResponse>({
    queryKey: ["documents", params],
    queryFn: async () => {
      const { data } = await apiClient.get("/documents", { params });
      return data;
    },
    // Poll while any document might still be processing — cheap at MVP
    // volumes and far simpler than wiring websockets for this feature.
    // Revisit if the dashboard shows this creating noticeable API load.
    refetchInterval: (query) => {
      const hasInFlight = query.state.data?.items.some(
        (d) => d.status === "pending" || d.status === "processing"
      );
      return hasInFlight ? 4000 : false;
    },
  });
}

export function useDocument(documentId: string | null) {
  return useQuery<DocumentDetail>({
    queryKey: ["document", documentId],
    queryFn: async () => {
      const { data } = await apiClient.get(`/documents/${documentId}`);
      return data;
    },
    enabled: !!documentId,
  });
}

export function useUploadDocument() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (file: File) => {
      const formData = new FormData();
      formData.append("file", file);
      const { data } = await apiClient.post("/documents/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      return data;
    },
    onSuccess: (data) => {
      toast.success(`${data.original_filename} uploaded — processing started.`);
      queryClient.invalidateQueries({ queryKey: ["documents"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-summary"] });
    },
    onError: (error: any) => {
      const detail = error?.response?.data?.detail;
      toast.error(detail || "Upload failed.");
    },
  });
}
