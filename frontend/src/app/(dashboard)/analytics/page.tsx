"use client";

import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from "recharts";
import { useDashboardSummary } from "@/hooks/use-dashboard";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";

const COLORS = ["#14B8A6", "#2A4E7C", "#D97706", "#16A34A", "#64748B", "#DC2626", "#0D9488", "#1E3A5F"];

export default function AnalyticsPage() {
  const { data } = useDashboardSummary();

  const statusData = data
    ? [
        { name: "Completed", value: data.counts.completed },
        { name: "Processing", value: data.counts.processing },
        { name: "Pending", value: data.counts.pending },
        { name: "Needs review", value: data.counts.needs_review },
        { name: "Failed", value: data.counts.failed },
      ].filter((d) => d.value > 0)
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Analytics</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Processing status distribution and category volume across your workspace.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Status distribution</CardTitle>
          </CardHeader>
          <CardContent>
            {statusData.length > 0 ? (
              <ResponsiveContainer width="100%" height={280}>
                <PieChart>
                  <Pie data={statusData} dataKey="value" nameKey="name" innerRadius={60} outerRadius={95} paddingAngle={2}>
                    {statusData.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <p className="py-12 text-center text-sm text-slate-400">No data yet.</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Category volume</CardTitle>
          </CardHeader>
          <CardContent>
            {data && data.category_breakdown.length > 0 ? (
              <ul className="space-y-3">
                {data.category_breakdown.map((c, i) => (
                  <li key={c.category} className="flex items-center justify-between text-sm">
                    <span className="flex items-center gap-2 capitalize text-navy-900 dark:text-slate-100">
                      <span className="h-2 w-2 rounded-full" style={{ backgroundColor: COLORS[i % COLORS.length] }} />
                      {c.category.replace(/_/g, " ")}
                    </span>
                    <span className="font-mono text-slate-500 dark:text-slate-400">{c.count}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="py-12 text-center text-sm text-slate-400">No categorized documents yet.</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
