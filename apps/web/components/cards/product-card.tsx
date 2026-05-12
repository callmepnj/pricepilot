"use client";

import type { ProductSummary } from "@deallens/shared";
import { Bell, Check, GitCompareArrows, Info, ShieldCheck, Star } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { toast } from "sonner";

import { BuyButton } from "@/components/buy-button";
import { SavedButton } from "@/components/saved-button";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useAppStore } from "@/store/app-store";
import { formatCurrency, formatOfferDisclosure } from "@/lib/utils";

function affiliateLabel(marketplace: string, affiliateUrl?: string | null) {
  const normalized = marketplace.toLowerCase();
  if (normalized === "amazon") return "Amazon Associates";
  if (affiliateUrl) return "Affiliate link";
  if (["flipkart", "myntra", "ajio", "jiomart", "reliance_digital", "croma"].includes(normalized)) {
    return "EarnKaro if configured";
  }
  return null;
}

function scorePercent(score: number) {
  return `${Math.round(score * 100)}%`;
}

export function ProductCard({ product, traceId }: { product: ProductSummary; traceId?: string | null }) {
  const [imageSrc, setImageSrc] = useState(product.image_url || "/images/placeholders/product.svg");
  const compareIds = useAppStore((state) => state.compareIds);
  const addCompare = useAppStore((state) => state.addCompare);
  const removeCompare = useAppStore((state) => state.removeCompare);
  const isCompared = compareIds.includes(product.id);

  return (
    <Card className="group overflow-hidden border-border/70 bg-card/80">
      <div className="relative aspect-square overflow-hidden">
        <Image
          src={imageSrc}
          alt={product.canonical_title}
          fill
          className="object-cover transition duration-500 group-hover:scale-105"
          sizes="(max-width: 768px) 100vw, 33vw"
          onError={() => setImageSrc("/images/placeholders/product.svg")}
        />
        <div className="absolute left-3 top-3 flex flex-wrap gap-2">
          {product.best_offer.badges.slice(0, 2).map((badge) => (
            <Badge key={badge} tone={badge === "Best Overall Deal" ? "success" : "accent"}>
              {badge}
            </Badge>
          ))}
        </div>
      </div>
      <div className="space-y-4 p-5">
        <div className="space-y-2">
          <div className="flex items-center justify-between gap-3">
            <Badge>{product.best_offer.marketplace}</Badge>
            <Badge tone={product.match_label === "Exact Match" || product.match_label === "Likely Match" ? "success" : "warning"}>
              {product.match_label}
            </Badge>
            {affiliateLabel(product.best_offer.marketplace, product.best_offer.affiliate_url) ? (
              <Badge tone="accent">{affiliateLabel(product.best_offer.marketplace, product.best_offer.affiliate_url)}</Badge>
            ) : null}
            <div className="flex items-center gap-1 text-sm text-amber-500">
              <Star className="h-4 w-4 fill-current" />
              {product.best_offer.rating}
              <span className="text-muted-foreground">({product.best_offer.review_count})</span>
            </div>
          </div>
          <Link href={`/product/${product.id}`} className="line-clamp-2 font-display text-lg font-semibold">
            {product.canonical_title}
          </Link>
          <p className="line-clamp-2 text-sm text-muted-foreground">{product.description}</p>
        </div>
        <div className="grid grid-cols-2 gap-3 rounded-3xl bg-muted/50 p-4 text-sm">
          <div>
            <div className="text-muted-foreground">Best price</div>
            <div className="font-semibold text-foreground">{formatCurrency(product.best_offer.price)}</div>
            <Badge tone={product.best_offer.price_verified ? "success" : product.best_offer.is_demo_data ? "warning" : "accent"} className="mt-1">
              {product.best_offer.price_label}
            </Badge>
          </div>
          <div>
            <div className="text-muted-foreground">Accuracy</div>
            <div className="font-semibold text-foreground">{scorePercent(product.accuracy_score)}</div>
            <div className="text-xs text-muted-foreground">Similarity {scorePercent(product.similarity_score)}</div>
          </div>
          <div>
            <div className="text-muted-foreground">Delivery</div>
            <div className="font-semibold text-foreground">{product.best_offer.delivery_time}</div>
          </div>
          <div>
            <div className="text-muted-foreground">Offers</div>
            <div className="font-semibold text-foreground">{product.offers.length} available</div>
            <div className="text-xs text-muted-foreground">{product.offers.map((offer) => offer.marketplace).slice(0, 3).join(", ")}</div>
          </div>
          <div>
            <div className="text-muted-foreground">Seller</div>
          <div className="flex items-center gap-1 font-semibold text-foreground">
              <ShieldCheck className="h-4 w-4 text-emerald-500" />
              {product.best_offer.seller_name}
            </div>
          </div>
        </div>
        {process.env.NODE_ENV === "development" ? (
          <details className="rounded-2xl border border-border/60 bg-muted/30 p-3 text-xs text-muted-foreground">
            <summary className="flex cursor-pointer items-center gap-2 font-medium text-foreground">
              <Info className="h-3.5 w-3.5" />
              Why this result?
            </summary>
            <div className="mt-2 space-y-1">
              <div>Accuracy: {scorePercent(product.accuracy_score)}</div>
              <div>Similarity: {scorePercent(product.similarity_score)}</div>
              <div>Source: {product.best_offer.source_label}</div>
              <div>Image: {product.image_source}</div>
              <div>{product.ranking_reason}</div>
            </div>
          </details>
        ) : null}
        <div className="flex flex-wrap gap-2">
          <Button
            variant={isCompared ? "secondary" : "outline"}
            size="sm"
            onClick={() => {
              if (isCompared) {
                removeCompare(product.id);
                toast.success("Removed from compare");
              } else {
                addCompare(product.id);
                toast.success("Added to compare");
              }
            }}
          >
            {isCompared ? <Check className="mr-2 h-4 w-4" /> : <GitCompareArrows className="mr-2 h-4 w-4" />}
            Compare
          </Button>
          <SavedButton productId={product.id} />
          <Link href={`/alerts?product=${product.id}`}>
            <Button variant="outline" size="sm">
              <Bell className="mr-2 h-4 w-4" />
              Price Alert
            </Button>
          </Link>
          <Link href={`/product/${product.id}`}>
            <Button variant="outline" size="sm">
              Compare prices
            </Button>
          </Link>
          <BuyButton
            traceId={traceId}
            marketplace={product.best_offer.marketplace}
            productId={product.id}
            offerId={product.best_offer.id}
            originalUrl={product.best_offer.product_url}
            sourcePage="search"
            isDemoData={product.best_offer.is_demo_data}
          />
        </div>
        <div className="text-xs text-muted-foreground">
          {product.best_offer.last_updated_label}. {formatOfferDisclosure(product.best_offer.is_demo_data)}
          {" "}Final price, stock, delivery, and availability are confirmed on the seller website.
          {" "}Product details may be incomplete or unverified unless provided by an approved API/feed.
        </div>
      </div>
    </Card>
  );
}
