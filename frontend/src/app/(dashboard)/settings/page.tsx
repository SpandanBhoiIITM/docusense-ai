"use client";

import { useState } from "react";
import { useCurrentUser } from "@/hooks/use-auth";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function SettingsPage() {
  const { data: user } = useCurrentUser();
  const [darkMode, setDarkMode] = useState(false);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Settings</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">Manage your workspace preferences.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Appearance</CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-navy-900 dark:text-slate-100">Dark mode</p>
            <p className="text-xs text-slate-400">Switch the interface to a dark color scheme.</p>
          </div>
          <button
            onClick={() => {
              setDarkMode((v) => !v);
              document.documentElement.classList.toggle("dark");
            }}
            className={`h-6 w-11 rounded-full transition-colors ${darkMode ? "bg-teal-500" : "bg-slate-300"}`}
          >
            <span
              className={`block h-5 w-5 translate-x-0.5 rounded-full bg-white transition-transform ${
                darkMode ? "translate-x-5" : ""
              }`}
            />
          </button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Account</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm">
          <p><span className="text-slate-400">Name:</span> {user?.full_name}</p>
          <p><span className="text-slate-400">Email:</span> {user?.email}</p>
          <p className="capitalize"><span className="text-slate-400">Role:</span> {user?.role}</p>
        </CardContent>
      </Card>
    </div>
  );
}
