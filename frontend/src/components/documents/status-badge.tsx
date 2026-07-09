import { Badge } from "@/components/ui/badge";
import type { DocumentStatus } from "@/types";

const LABELS: Record<DocumentStatus, string> = {
  pending: "Pending",
  processing: "Processing",
  completed: "Completed",
  failed: "Failed",
  needs_review: "Needs review",
};

export function StatusBadge({ status }: { status: DocumentStatus }) {
  return <Badge tone={status}>{LABELS[status]}</Badge>;
}
