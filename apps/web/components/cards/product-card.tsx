"use client";

import type { ProductSummary } from "@deallens/shared";
import { Bell, Check, GitCompareArrows, ShieldCheck, Star } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { toast } from "sonner";

import { BuyButton } from "@/components/buy-button";
import { SavedButton } from "@/components/saved-button";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useAppStore } from "@/store/app-store";
import { formatCurrency, formatOfferDisclosure } from "@/lib/utils";

export function ProductCard({ product }: { product: ProductSummary }) {
  const compareIds = useAppStore((state) => state.compareIds);
  const addCompare = useAppStore((state) => state.addCompare);
  const removeCompare = useAppStore((state) => state.removeCompare);
  const isCompared = compareIds.includes(product.id);

  return (
    <Card className="group overflow-hidden border-border/70 bg-card/80">
      <div className="relative aspect-square overflow-hidden">
        <Image
          src={product.image_url}
          alt={product.canonical_title}
          fill
          className="object-cover transition duration-500 group-hover:scale-105"
          sizes="(max-width: 768px) 100vw, 33vw"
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
          </div>
          <div>
            <div className="text-muted-foreground">Deal score</div>
            <div className="font-semibold text-foreground">{Math.round(product.best_offer.deal?.deal_score ?? 0)}/100</div>
          </div>
          <div>
            <div className="text-muted-foreground">Delivery</div>
            <div className="font-semibold text-foreground">{product.best_offer.delivery_time}</div>
          </div>
          <div>
            <div className="text-muted-foreground">Seller</div>
          <div className="flex items-center gap-1 font-semibold text-foreground">
              <ShieldCheck className="h-4 w-4 text-emerald-500" />
              {product.best_offer.seller_name}
            </div>
          </div>
        </div>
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
          <BuyButton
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
        </div>
      </div>
    </Card>
  );
}
