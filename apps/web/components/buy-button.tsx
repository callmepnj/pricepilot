"use client";

import { ExternalLink } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { recordOutboundClick, resolveAffiliateLink } from "@/lib/api";

function sellerLabel(marketplace: string) {
  const normalized = marketplace.toLowerCase();
  if (normalized === "amazon") return "View on Amazon";
  if (normalized === "flipkart") return "View on Flipkart";
  if (normalized === "myntra") return "View on Myntra";
  if (normalized === "ajio") return "View on AJIO";
  if (normalized === "jiomart") return "View on JioMart";
  return "View on Seller Website";
}

function isValidHttpUrl(url: string) {
  try {
    const parsed = new URL(url);
    return parsed.protocol === "http:" || parsed.protocol === "https:";
  } catch {
    return false;
  }
}

export function BuyButton({
  traceId,
  marketplace,
  productId,
  offerId,
  originalUrl,
  sourcePage,
  isDemoData = false,
  label
}: {
  traceId?: string | null;
  marketplace: string;
  productId: string;
  offerId: string;
  originalUrl: string;
  sourcePage: string;
  isDemoData?: boolean;
  label?: string;
}) {
  const buttonLabel = label ?? sellerLabel(marketplace);

  return (
    <Button
      size="sm"
      onClick={async () => {
        try {
          const resolved = await resolveAffiliateLink({
            trace_id: traceId,
            marketplace,
            original_url: originalUrl,
            product_id: productId,
            candidate_id: offerId,
            source_page: sourcePage
          });
          await recordOutboundClick({
            trace_id: traceId,
            product_id: productId,
            offer_id: offerId,
            candidate_id: offerId,
            marketplace,
            original_url: originalUrl,
            affiliate_url: resolved.affiliate_url,
            clicked_url: resolved.clicked_url,
            affiliate_network: resolved.affiliate_network,
            source_page: sourcePage,
            referrer: typeof window !== "undefined" ? window.location.href : undefined
          });
          toast.success(isDemoData ? "Demo/mock listing opened. Verify the live marketplace listing before purchase." : "Verify the final marketplace price and terms before purchase.");
          window.open(resolved.clicked_url, "_blank", "noopener,noreferrer");
        } catch (error) {
          if (isValidHttpUrl(originalUrl)) {
            toast.warning("Affiliate resolver unavailable. Opening the original seller URL.");
            window.open(originalUrl, "_blank", "noopener,noreferrer");
            return;
          }
          toast.error(error instanceof Error ? error.message : "Unable to open seller link");
        }
      }}
    >
      <ExternalLink className="mr-2 h-4 w-4" />
      {buttonLabel}
    </Button>
  );
}
