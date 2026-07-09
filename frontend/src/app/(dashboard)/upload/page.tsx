"use client";

import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { UploadCloud, FileText } from "lucide-react";
import { useUploadDocument, useDocuments } from "@/hooks/use-documents";
import { Card, CardContent } from "@/components/ui/card";
import { StatusBadge } from "@/components/documents/status-badge";
import { cn } from "@/lib/utils";

const ACCEPTED_TYPES = {
  "application/pdf": [".pdf"],
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
  "image/png": [".png"],
  "image/jpeg": [".jpg", ".jpeg"],
  "image/tiff": [".tiff", ".tif"],
};

export default function UploadPage() {
  const upload = useUploadDocument();
  const { data: recentDocs } = useDocuments({ page: 1, page_size: 10 });

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      acceptedFiles.forEach((file) => upload.mutate(file));
    },
    [upload]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxSize: 25 * 1024 * 1024,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Upload documents</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          PDF, DOCX, PNG, JPEG, or TIFF — up to 25 MB each.
        </p>
      </div>

      <div
        {...getRootProps()}
        className={cn(
          "flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-14 text-center transition-colors",
          isDragActive
            ? "border-teal-500 bg-teal-500/5"
            : "border-slate-300 hover:border-teal-400 dark:border-navy-700"
        )}
      >
        <input {...getInputProps()} />
        <UploadCloud className="h-10 w-10 text-teal-500" />
        <p className="mt-4 text-sm font-medium text-navy-900 dark:text-slate-100">
          {isDragActive ? "Drop files to upload" : "Drag and drop files here, or click to browse"}
        </p>
        <p className="mt-1 text-xs text-slate-400">Multiple files supported</p>
      </div>

      <div>
        <h2 className="mb-3 font-display text-lg font-semibold text-navy-900 dark:text-slate-50">
          Recent uploads
        </h2>
        <div className="space-y-2">
          {recentDocs?.items.length === 0 && (
            <p className="text-sm text-slate-400">No documents uploaded yet.</p>
          )}
          {recentDocs?.items.map((doc) => (
            <Card key={doc.id}>
              <CardContent className="flex items-center justify-between py-3">
                <div className="flex items-center gap-3">
                  <FileText className="h-4 w-4 text-slate-400" />
                  <div>
                    <p className="text-sm font-medium text-navy-900 dark:text-slate-100">
                      {doc.original_filename}
                    </p>
                    <p className="text-xs text-slate-400">
                      {new Date(doc.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>
                <StatusBadge status={doc.status} />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
