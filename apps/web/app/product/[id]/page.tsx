"use client";

import { useQuery } from "@tanstack/react-query";
import { Bell, ShieldCheck, Star } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { BuyButton } from "@/components/buy-button";
import { PriceHistoryChart } from "@/components/charts/price-history-chart";
import { SavedButton } from "@/components/saved-button";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { getPriceHistory, getProduct } from "@/lib/api";
import { formatCurrency, formatOfferDisclosure, formatSpecValue } from "@/lib/utils";
import { useAppStore } from "@/store/app-store";

export default function ProductDetailPage() {
  const params = useParams<{ id: string }>();
  const addViewed = useAppStore((state) => state.addViewed);
  const [imageSrc, setImageSrc] = useState("/images/placeholders/product.svg");
  const productQuery = useQuery({
    queryKey: ["product", params.id],
    queryFn: () => getProduct(params.id),
    enabled: Boolean(params.id)
  });
  const priceHistoryQuery = useQuery({
    queryKey: ["price-history", params.id],
    queryFn: () => getPriceHistory(params.id),
    enabled: Boolean(params.id)
  });

  useEffect(() => {
    if (productQuery.data) {
      addViewed(productQuery.data.id);
      setImageSrc(productQuery.data.image_url || "/images/placeholders/product.svg");
    }
  }, [productQuery.data, addViewed]);

  const product = productQuery.data;
  const priceInfo = priceHistoryQuery.data;

  if (!product) {
    return <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">Loading product...</div>;
  }

  return (
    <div className="mx-auto max-w-7xl space-y-8 px-4 py-10 lg:px-8">
      <div className="grid gap-8 xl:grid-cols-[0.9fr,1.1fr]">
        <Card className="overflow-hidden">
          <div className="relative aspect-square">
            <Image src={imageSrc} alt={product.canonical_title} fill className="object-cover" onError={() => setImageSrc("/images/placeholders/product.svg")} />
          </div>
        </Card>
        <div className="space-y-5">
          <div className="space-y-3">
            <div className="flex flex-wrap gap-2">
              <Badge tone="accent">{product.category}</Badge>
              <Badge tone="success">{product.best_offer.marketplace}</Badge>
              <Badge tone="warning">{Math.round(product.best_offer.deal?.deal_score ?? 0)}/100 Deal score</Badge>
            </div>
            <h1 className="font-display text-4xl font-semibold">{product.canonical_title}</h1>
            <p className="text-muted-foreground">{product.description}</p>
          </div>
          <Card className="grid gap-4 p-5 md:grid-cols-2">
            <div>
              <div className="text-sm text-muted-foreground">Best marketplace offer</div>
              <div className="mt-1 text-3xl font-semibold">{formatCurrency(product.best_offer.price)}</div>
              <div className="mt-2 text-sm text-muted-foreground">MRP {formatCurrency(product.best_offer.mrp)}</div>
              <Badge tone={product.best_offer.price_verified ? "success" : product.best_offer.is_demo_data ? "warning" : "accent"} className="mt-3">
                {product.best_offer.price_label}
              </Badge>
            </div>
            <div className="grid gap-2 text-sm">
              <div className="flex items-center gap-2">
                <Star className="h-4 w-4 fill-current text-amber-500" />
                {product.best_offer.rating} from {product.best_offer.review_count} reviews
              </div>
              <div className="flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-emerald-500" />
                {product.best_offer.seller_name}
              </div>
              <div>{product.best_offer.delivery_time} delivery</div>
              <div>{product.best_offer.return_policy}</div>
            </div>
          </Card>
          <div className="flex flex-wrap gap-3">
            <Link href={`/alerts?product=${product.id}`}>
              <Button>
                <Bell className="mr-2 h-4 w-4" />
                Track price
              </Button>
            </Link>
            <SavedButton productId={product.id} />
            <BuyButton
              marketplace={product.best_offer.marketplace}
              productId={product.id}
              offerId={product.best_offer.id}
              originalUrl={product.best_offer.product_url}
              sourcePage="product"
              isDemoData={product.best_offer.is_demo_data}
              label={`Buy on ${product.best_offer.marketplace}`}
            />
          </div>
          <div className="rounded-3xl border border-amber-500/20 bg-amber-500/10 p-4 text-sm text-muted-foreground">
            Final price and availability should be verified on the marketplace listing before purchase. Some links may be affiliate links.{" "}
            {product.best_offer.is_demo_data ? "This offer is currently running in demo/mock mode." : ""}
          </div>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.1fr,0.9fr]">
        <Card className="space-y-5 p-6">
          <div className="font-display text-2xl font-semibold">Price history</div>
          {priceInfo?.price_history?.length ? (
            <PriceHistoryChart data={priceInfo.price_history} />
          ) : (
            <div className="rounded-3xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
              Price history will appear after we track this product for some time.
            </div>
          )}
          {priceInfo?.series?.length ? (
            <div className="flex flex-wrap gap-2">
              {priceInfo.series.map((series) => (
                <Badge key={series.marketplace}>{series.marketplace}: {series.points.length} snapshots</Badge>
              ))}
            </div>
          ) : null}
          {priceInfo ? (
            <div className="grid gap-3 md:grid-cols-4">
              <div className="rounded-3xl bg-muted/50 p-4">
                <div className="text-sm text-muted-foreground">Current</div>
                <div className="mt-1 font-semibold">{formatCurrency(priceInfo.current_price)}</div>
              </div>
              <div className="rounded-3xl bg-muted/50 p-4">
                <div className="text-sm text-muted-foreground">30-day low</div>
                <div className="mt-1 font-semibold">{formatCurrency(priceInfo.lowest_price_30_days)}</div>
              </div>
              <div className="rounded-3xl bg-muted/50 p-4">
                <div className="text-sm text-muted-foreground">Fake discount risk</div>
                <div className="mt-1 font-semibold capitalize">{priceInfo.fake_discount_risk}</div>
              </div>
              <div className="rounded-3xl bg-muted/50 p-4">
                <div className="text-sm text-muted-foreground">Recommendation</div>
                <div className="mt-1 font-semibold">{priceInfo.recommendation}</div>
              </div>
            </div>
          ) : null}
          <div className="text-sm text-muted-foreground">
            Price intelligence and fake-discount signals are informational only and may rely on limited or demo data in this MVP.
          </div>
        </Card>
        <Card className="space-y-5 p-6">
          <div className="font-display text-2xl font-semibold">Review AI summary</div>
          <p className="text-muted-foreground">{product.review_insights.summary}</p>
          <div className="text-sm text-muted-foreground">
            AI-generated review insights may miss nuance, vary by source quality, and should not replace checking the underlying marketplace reviews.
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <div className="mb-2 font-medium">Pros</div>
              <ul className="space-y-2 text-sm text-muted-foreground">
                {product.review_insights.pros.map((item) => (
                  <li key={item}>- {item}</li>
                ))}
              </ul>
            </div>
            <div>
              <div className="mb-2 font-medium">Cons</div>
              <ul className="space-y-2 text-sm text-muted-foreground">
                {product.review_insights.cons.map((item) => (
                  <li key={item}>- {item}</li>
                ))}
              </ul>
            </div>
          </div>
          <div className="rounded-3xl border border-emerald-500/20 bg-emerald-500/10 p-4 text-sm">
            {product.review_insights.trust_signal}
          </div>
        </Card>
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        <Card className="space-y-4 p-6">
          <div className="font-display text-2xl font-semibold">All marketplace offers</div>
          {product.offers.map((offer) => (
            <div key={offer.id} className="rounded-3xl border border-border/70 p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="font-medium capitalize">{offer.marketplace}</div>
                  <div className="text-sm text-muted-foreground">{offer.seller_name}</div>
                </div>
                <div className="text-right">
                  <div className="font-semibold">{formatCurrency(offer.price)}</div>
                  <div className="text-sm text-muted-foreground">{offer.delivery_time}</div>
                </div>
              </div>
              <div className="mt-3 flex flex-wrap items-center gap-2">
                <Badge tone={offer.price_verified ? "success" : offer.is_demo_data ? "warning" : "accent"}>{offer.price_label}</Badge>
                {offer.badges.map((badge) => (
                  <Badge key={badge} tone={badge === "Best Overall Deal" ? "success" : "accent"}>
                    {badge}
                  </Badge>
                ))}
                <span className="text-xs text-muted-foreground">{offer.last_updated_label}</span>
              </div>
              <div className="mt-3 text-xs text-muted-foreground">{formatOfferDisclosure(offer.is_demo_data)}</div>
              <div className="mt-3">
                <BuyButton
                  marketplace={offer.marketplace}
                  productId={product.id}
                  offerId={offer.id}
                  originalUrl={offer.product_url}
                  sourcePage="product_offer"
                  isDemoData={offer.is_demo_data}
                  label={`View on ${offer.marketplace}`}
                />
              </div>
            </div>
          ))}
        </Card>
        <Card className="space-y-4 p-6">
          <div className="font-display text-2xl font-semibold">Specifications</div>
          <div className="grid gap-3">
            {Object.entries(product.specifications).map(([key, value]) => (
              <div key={key} className="flex items-center justify-between rounded-3xl bg-muted/50 p-4 text-sm">
                <span className="text-muted-foreground">{key}</span>
                <span className="font-medium">{formatSpecValue(value)}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
