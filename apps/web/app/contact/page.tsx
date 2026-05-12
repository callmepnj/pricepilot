"use client";

import { useMutation } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { submitContact } from "@/lib/api";

export default function ContactPage() {
  const [form, setForm] = useState({ name: "", email: "", subject: "", message: "", category: "general" });
  const validationMessage = useMemo(() => {
    if (!form.name.trim() || !form.email.trim() || !form.subject.trim() || !form.message.trim()) {
      return "Please complete all required fields.";
    }
    return null;
  }, [form]);
  const mutation = useMutation({
    mutationFn: () => {
      if (validationMessage) {
        throw new Error(validationMessage);
      }
      return submitContact(form);
    },
    onSuccess: () => {
      toast.success("Message sent");
      setForm({ name: "", email: "", subject: "", message: "", category: "general" });
    },
    onError: (error) => toast.error(error instanceof Error ? error.message : "Unable to send message")
  });
  return (
    <div className="mx-auto max-w-3xl px-4 py-12 lg:px-8">
      <Card className="space-y-5 p-8">
        <div>
          <h1 className="font-display text-4xl font-semibold">Contact DealLens AI</h1>
          <p className="mt-2 text-muted-foreground">Use this form for support, affiliate readiness questions, partnerships, or data-source clarifications.</p>
        </div>
        <div className="rounded-3xl bg-muted/50 p-4 text-sm text-muted-foreground">
          Contact submissions are stored to respond to support requests and improve compliance operations. Please avoid sending bank documents, PAN images, API secrets, or payment details through this MVP form.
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
        {validationMessage ? <div className="text-sm text-amber-600 dark:text-amber-400">{validationMessage}</div> : null}
        <Button onClick={() => mutation.mutate()} disabled={mutation.isPending}>
          Send message
        </Button>
      </Card>
    </div>
  );
}
