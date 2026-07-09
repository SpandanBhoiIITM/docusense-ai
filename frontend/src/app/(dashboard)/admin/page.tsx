"use client";

import { useState } from "react";
import { Check, X } from "lucide-react";
import {
  useAdminUsers, useUpdateUserRole, useUpdateUserStatus, useReviewQueue, useSubmitReviewDecision,
} from "@/hooks/use-admin";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import type { Role } from "@/types";

const ROLES: Role[] = ["admin", "manager", "analyst", "viewer"];

export default function AdminPage() {
  const [tab, setTab] = useState<"users" | "review">("users");

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Admin</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">Manage users, roles, and the review queue.</p>
      </div>

      <div className="flex gap-2 border-b border-slate-200 dark:border-navy-800">
        {(["users", "review"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`border-b-2 px-4 py-2 text-sm font-medium capitalize ${
              tab === t ? "border-teal-500 text-teal-600" : "border-transparent text-slate-500"
            }`}
          >
            {t === "review" ? "Review queue" : "Users"}
          </button>
        ))}
      </div>

      {tab === "users" ? <UsersTable /> : <ReviewQueueTable />}
    </div>
  );
}

function UsersTable() {
  const { data: users } = useAdminUsers();
  const updateRole = useUpdateUserRole();
  const updateStatus = useUpdateUserStatus();

  return (
    <Card>
      <CardContent className="p-0">
        <table className="w-full text-sm">
          <thead className="border-b border-slate-100 text-left text-xs uppercase text-slate-400 dark:border-navy-800">
            <tr>
              <th className="p-3">Name</th>
              <th className="p-3">Email</th>
              <th className="p-3">Role</th>
              <th className="p-3">Status</th>
            </tr>
          </thead>
          <tbody>
            {users?.map((user) => (
              <tr key={user.id} className="border-b border-slate-50 dark:border-navy-800">
                <td className="p-3 text-navy-900 dark:text-slate-100">{user.full_name}</td>
                <td className="p-3 text-slate-500">{user.email}</td>
                <td className="p-3">
                  <select
                    value={user.role}
                    onChange={(e) => updateRole.mutate({ userId: user.id, role: e.target.value as Role })}
                    className="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs dark:border-navy-700 dark:bg-navy-950"
                  >
                    {ROLES.map((r) => (
                      <option key={r} value={r}>{r}</option>
                    ))}
                  </select>
                </td>
                <td className="p-3">
                  <Button
                    size="sm"
                    variant={user.is_active ? "outline" : "danger"}
                    onClick={() => updateStatus.mutate({ userId: user.id, isActive: !user.is_active })}
                  >
                    {user.is_active ? "Active" : "Deactivated"}
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </CardContent>
    </Card>
  );
}

function ReviewQueueTable() {
  const { data } = useReviewQueue();
  const decide = useSubmitReviewDecision();

  if (data?.items.length === 0) {
    return <p className="text-sm text-slate-400">Nothing waiting for review. Nice work.</p>;
  }

  return (
    <div className="space-y-3">
      {data?.items.map((item) => (
        <Card key={item.extraction_id}>
          <CardHeader>
            <CardTitle className="text-base">{item.original_filename}</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="mb-2 text-sm text-slate-500 dark:text-slate-400">{item.summary}</p>
            {item.confidence_score !== null && (
              <p className="mb-3 font-mono text-xs text-slate-400">
                Confidence: {(item.confidence_score * 100).toFixed(0)}%
              </p>
            )}
            <div className="flex gap-2">
              <Button size="sm" variant="primary"
                      onClick={() => decide.mutate({ extractionId: item.extraction_id, approved: true })}>
                <Check className="h-4 w-4" /> Approve
              </Button>
              <Button size="sm" variant="danger"
                      onClick={() => decide.mutate({ extractionId: item.extraction_id, approved: false })}>
                <X className="h-4 w-4" /> Reject
              </Button>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
