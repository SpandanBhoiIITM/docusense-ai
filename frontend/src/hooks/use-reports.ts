"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import { toast } from "sonner";

interface Report {
  id: string;
  report_type: string;
  file_format: string;
  date_range_start: string | null;
  date_range_end: string | null;
  download_url: string | null;
  created_at: string;
}

interface GenerateReportPayload {
  report_type: "daily" | "monthly";
  file_format: "pdf" | "xlsx";
  date_range_start: string;
  date_range_end: string;
}

export function useReports() {
  return useQuery<Report[]>({
    queryKey: ["reports"],
    queryFn: async () => (await apiClient.get("/reports")).data,
  });
}

export function useGenerateReport() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: GenerateReportPayload) => (await apiClient.post("/reports/generate", payload)).data,
    onSuccess: () => {
      toast.success("Report generated.");
      queryClient.invalidateQueries({ queryKey: ["reports"] });
    },
    onError: () => toast.error("Could not generate report."),
  });
}
