"use client";

import { Button } from "@/components/ui/button";

export default function Error({ reset }: { error: Error; reset: () => void }) {
  return (
    <div className="mx-auto flex min-h-[60vh] max-w-2xl flex-col items-center justify-center gap-4 px-4 text-center">
      <h2 className="font-display text-3xl font-semibold">Something slipped during the shopping run</h2>
      <p className="text-muted-foreground">The page hit an unexpected issue. You can retry safely without losing the overall app state.</p>
      <Button onClick={reset}>Retry</Button>
    </div>
  );
}
