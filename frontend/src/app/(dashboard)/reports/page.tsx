"use client";

import { useState } from "react";
import { Download, FileSpreadsheet, FileType } from "lucide-react";
import { useReports, useGenerateReport } from "@/hooks/use-reports";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

function todayISO() {
  return new Date().toISOString().slice(0, 10);
}
function firstOfMonthISO() {
  const d = new Date();
  return new Date(d.getFullYear(), d.getMonth(), 1).toISOString().slice(0, 10);
}

export default function ReportsPage() {
  const [start, setStart] = useState(firstOfMonthISO());
  const [end, setEnd] = useState(todayISO());
  const [format, setFormat] = useState<"pdf" | "xlsx">("xlsx");
  const { data: reports } = useReports();
  const generate = useGenerateReport();

  function handleGenerate() {
    generate.mutate({
      report_type: "monthly",
      file_format: format,
      date_range_start: start,
      date_range_end: end,
    });
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Reports</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Generate a processing report for a date range and download it as Excel or PDF.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Generate a report</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-wrap items-end gap-4">
          <div>
            <label className="mb-1 block text-xs text-slate-500">Start date</label>
            <Input type="date" value={start} onChange={(e) => setStart(e.target.value)} className="w-40" />
          </div>
          <div>
            <label className="mb-1 block text-xs text-slate-500">End date</label>
            <Input type="date" value={end} onChange={(e) => setEnd(e.target.value)} className="w-40" />
          </div>
          <div className="flex gap-2">
            <Button
              type="button"
              variant={format === "xlsx" ? "primary" : "outline"}
              onClick={() => setFormat("xlsx")}
            >
              <FileSpreadsheet className="h-4 w-4" /> Excel
            </Button>
            <Button
              type="button"
              variant={format === "pdf" ? "primary" : "outline"}
              onClick={() => setFormat("pdf")}
            >
              <FileType className="h-4 w-4" /> PDF
            </Button>
          </div>
          <Button variant="accent" onClick={handleGenerate} disabled={generate.isPending}>
            {generate.isPending ? "Generating…" : "Generate report"}
          </Button>
        </CardContent>
      </Card>

      <div>
        <h2 className="mb-3 font-display text-lg font-semibold text-navy-900 dark:text-slate-50">
          Previous reports
        </h2>
        <div className="space-y-2">
          {reports?.length === 0 && <p className="text-sm text-slate-400">No reports generated yet.</p>}
          {reports?.map((report) => (
            <Card key={report.id}>
              <CardContent className="flex items-center justify-between py-3">
                <div>
                  <p className="text-sm font-medium text-navy-900 dark:text-slate-100">
                    {report.date_range_start} → {report.date_range_end} · {report.file_format.toUpperCase()}
                  </p>
                  <p className="text-xs text-slate-400">{new Date(report.created_at).toLocaleString()}</p>
                </div>
                {report.download_url && (
                  <a href={report.download_url} target="_blank" rel="noreferrer">
                    <Button variant="outline" size="sm">
                      <Download className="h-4 w-4" /> Download
                    </Button>
                  </a>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
