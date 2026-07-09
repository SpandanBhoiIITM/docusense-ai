"use client";

import { FileStack, Clock, Loader2, CheckCircle2, XCircle, AlertTriangle } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Tooltip, CartesianGrid } from "recharts";
import { useDashboardSummary } from "@/hooks/use-dashboard";
import { StatCard } from "@/components/dashboard/stat-card";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

export default function DashboardPage() {
  const { data, isLoading } = useDashboardSummary();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Dashboard</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Live overview of document processing across your workspace.
        </p>
      </div>

      {isLoading || !data ? (
        <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-5">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-24 animate-pulse rounded-lg bg-slate-200 dark:bg-navy-800" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-5">
          <StatCard label="Total documents" value={data.counts.total} icon={FileStack} accent="teal" />
          <StatCard label="Pending" value={data.counts.pending} icon={Clock} accent="warning" />
          <StatCard label="Processing" value={data.counts.processing} icon={Loader2} accent="teal" />
          <StatCard label="Completed" value={data.counts.completed} icon={CheckCircle2} accent="success" />
          <StatCard label="Failed" value={data.counts.failed} icon={XCircle} accent="danger" />
        </div>
      )}

      {data && data.counts.needs_review > 0 && (
        <div className="flex items-center gap-2 rounded-md border border-warning/30 bg-warning/10 px-4 py-3 text-sm text-warning">
          <AlertTriangle className="h-4 w-4 shrink-0" />
          {data.counts.needs_review} document{data.counts.needs_review === 1 ? "" : "s"} waiting in the manual
          review queue.
        </div>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Documents by category</CardTitle>
        </CardHeader>
        <CardContent>
          {data && data.category_breakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={data.category_breakdown}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="category" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#14B8A6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="py-12 text-center text-sm text-slate-400">
              No categorized documents yet. Upload a document to see the breakdown here.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
