"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard, Upload, Search, BarChart3, FileText, Shield, Settings, LogOut, FileScan,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useCurrentUser, useLogout } from "@/hooks/use-auth";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard, roles: ["admin", "manager", "analyst", "viewer"] },
  { href: "/upload", label: "Upload", icon: Upload, roles: ["admin", "manager", "analyst"] },
  { href: "/search", label: "Search", icon: Search, roles: ["admin", "manager", "analyst", "viewer"] },
  { href: "/analytics", label: "Analytics", icon: BarChart3, roles: ["admin", "manager", "analyst", "viewer"] },
  { href: "/reports", label: "Reports", icon: FileText, roles: ["admin", "manager", "analyst"] },
  { href: "/admin", label: "Admin", icon: Shield, roles: ["admin", "manager"] },
  { href: "/settings", label: "Settings", icon: Settings, roles: ["admin", "manager", "analyst", "viewer"] },
];

export function Sidebar() {
  const pathname = usePathname();
  const { data: user } = useCurrentUser();
  const logout = useLogout();

  const visibleItems = NAV_ITEMS.filter((item) => !user || item.roles.includes(user.role));

  return (
    <aside className="flex h-screen w-60 flex-col border-r border-navy-800 bg-navy-950 text-slate-300">
      <div className="flex items-center gap-2 px-5 py-5">
        <FileScan className="h-6 w-6 text-teal-400" />
        <span className="font-display text-lg font-semibold text-slate-50">DocuSense AI</span>
      </div>

      <nav className="flex-1 space-y-1 px-3">
        {visibleItems.map((item) => {
          const active = pathname.startsWith(item.href);
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                active ? "bg-navy-800 text-teal-400" : "hover:bg-navy-900 hover:text-slate-100"
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-navy-800 px-3 py-4">
        {user && (
          <div className="mb-2 px-3">
            <p className="truncate text-sm font-medium text-slate-100">{user.full_name}</p>
            <p className="truncate text-xs capitalize text-slate-500">{user.role}</p>
          </div>
        )}
        <button
          onClick={logout}
          className="flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm text-slate-400 hover:bg-navy-900 hover:text-slate-100"
        >
          <LogOut className="h-4 w-4" />
          Log out
        </button>
      </div>
    </aside>
  );
}
