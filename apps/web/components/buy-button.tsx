"use client";

import { ExternalLink } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { generateAffiliateLink, recordOutboundClick } from "@/lib/api";

export function BuyButton({
  marketplace,
  productId,
  offerId,
  originalUrl,
  sourcePage,
  isDemoData = false,
  label = "Buy Now"
}: {
  marketplace: string;
  productId: string;
  offerId: string;
  originalUrl: string;
  sourcePage: string;
  isDemoData?: boolean;
  label?: string;
}) {
  return (
    <Button
      size="sm"
      onClick={async () => {
        try {
          const link = await generateAffiliateLink({
            marketplace,
            original_url: originalUrl,
            product_id: productId,
            offer_id: offerId,
            source_page: sourcePage
          });
          await recordOutboundClick({
            product_id: productId,
            offer_id: offerId,
            marketplace,
            original_url: originalUrl,
            affiliate_url: link.affiliate_url,
            tracking_id: link.tracking_id,
            source_page: sourcePage,
            referrer: typeof window !== "undefined" ? window.location.href : undefined
          });
          toast.success(isDemoData ? "Demo/mock listing opened. Verify the live marketplace listing before purchase." : "Verify the final marketplace price and terms before purchase.");
          window.open(link.affiliate_url, "_blank", "noopener,noreferrer");
        } catch (error) {
          toast.error(error instanceof Error ? error.message : "Unable to open seller link");
        }
      }}
    >
      <ExternalLink className="mr-2 h-4 w-4" />
      {label}
    </Button>
  );
}
