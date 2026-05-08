"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useAppStore } from "@/store/app-store";

export function AdminGate({ children }: { children: React.ReactNode }) {
  const token = useAppStore((state) => state.adminToken);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (!token && pathname !== "/admin/login") {
      router.replace("/admin/login");
    }
  }, [token, pathname, router]);

  if (pathname === "/admin/login") {
    return <>{children}</>;
  }

  if (!token) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-12">
        <Card className="space-y-4 p-8 text-center">
          <div className="font-display text-2xl font-semibold">Admin sign-in required</div>
          <p className="text-muted-foreground">Admin dashboards are protected. Sign in with the configured admin account to inspect bots, affiliate readiness, and traces.</p>
          <Link href="/admin/login">
            <Button>Go to admin login</Button>
          </Link>
        </Card>
      </div>
    );
  }
  return <>{children}</>;
}
