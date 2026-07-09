"use client";

import { useCurrentUser } from "@/hooks/use-auth";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function ProfilePage() {
  const { data: user } = useCurrentUser();

  return (
    <div className="space-y-6">
      <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Profile</h1>

      <Card>
        <CardContent className="flex items-center gap-4 pt-6">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-navy-700 font-display text-xl text-white">
            {user?.full_name?.charAt(0) ?? "?"}
          </div>
          <div>
            <p className="text-lg font-medium text-navy-900 dark:text-slate-100">{user?.full_name}</p>
            <p className="text-sm text-slate-500">{user?.email}</p>
            <Badge tone="neutral" className="mt-2 capitalize">{user?.role}</Badge>
          </div>
        </CardContent>
      </Card>

      {!user?.is_email_verified && (
        <div className="rounded-md border border-warning/30 bg-warning/10 px-4 py-3 text-sm text-warning">
          Your email address is not yet verified. Check your inbox for a verification link.
        </div>
      )}
    </div>
  );
}
