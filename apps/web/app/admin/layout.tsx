"use client";

import type { ReactNode } from "react";
import { usePathname } from "next/navigation";

import { AdminGate } from "@/components/admin/admin-gate";
import { AdminNav } from "@/components/admin/admin-nav";

export default function AdminLayout({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  if (pathname === "/admin/login") {
    return <>{children}</>;
  }
  return (
    <AdminGate>
      <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
        <AdminNav />
        {children}
      </div>
    </AdminGate>
  );
}
