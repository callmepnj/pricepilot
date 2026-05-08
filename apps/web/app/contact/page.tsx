"use client";

import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { submitContact } from "@/lib/api";

export default function ContactPage() {
  const [form, setForm] = useState({ name: "", email: "", subject: "", message: "", category: "general" });
  const mutation = useMutation({
    mutationFn: () => submitContact(form),
    onSuccess: () => {
      toast.success("Message sent");
      setForm({ name: "", email: "", subject: "", message: "", category: "general" });
    },
    onError: () => toast.error("Unable to send message")
  });
  return (
    <div className="mx-auto max-w-3xl px-4 py-12 lg:px-8">
      <Card className="space-y-5 p-8">
        <div>
          <h1 className="font-display text-4xl font-semibold">Contact DealLens AI</h1>
          <p className="mt-2 text-muted-foreground">Use this form for support, affiliate readiness questions, partnerships, or data-source clarifications.</p>
        </div>
        <Input value={form.name} onChange={(event) => setForm((state) => ({ ...state, name: event.target.value }))} placeholder="Name" />
        <Input value={form.email} onChange={(event) => setForm((state) => ({ ...state, email: event.target.value }))} placeholder="Email" />
        <Input value={form.subject} onChange={(event) => setForm((state) => ({ ...state, subject: event.target.value }))} placeholder="Subject" />
        <textarea
          value={form.message}
          onChange={(event) => setForm((state) => ({ ...state, message: event.target.value }))}
          placeholder="Message"
          className="min-h-40 w-full rounded-3xl border border-input bg-background px-4 py-3 text-sm outline-none"
        />
        <Button onClick={() => mutation.mutate()}>Send message</Button>
      </Card>
    </div>
  );
}
