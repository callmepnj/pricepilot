"use client";

import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { adminLogin } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export default function AdminLoginPage() {
  const router = useRouter();
  const setAdminToken = useAppStore((state) => state.setAdminToken);
  const [email, setEmail] = useState("admin@deallens.ai");
  const [password, setPassword] = useState("DealLensAdmin123!");
  const mutation = useMutation({
    mutationFn: () => adminLogin(email, password),
    onSuccess: (result) => {
      setAdminToken(result.access_token);
      toast.success("Admin login successful");
      router.push("/admin");
    },
    onError: () => toast.error("Admin login failed")
  });

  return (
    <div className="mx-auto max-w-md px-4 py-16">
      <Card className="space-y-5 p-8">
        <div>
          <h1 className="font-display text-3xl font-semibold">Admin login</h1>
          <p className="mt-2 text-sm text-muted-foreground">Use the configured demo admin credentials for the MVP.</p>
        </div>
        <Input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="Admin email" />
        <Input value={password} onChange={(event) => setPassword(event.target.value)} type="password" placeholder="Password" />
        <Button className="w-full" onClick={() => mutation.mutate()}>
          Sign in
        </Button>
      </Card>
    </div>
  );
}
