"use client";

import { useQuery } from "@tanstack/react-query";
import Image from "next/image";

import { BuyButton } from "@/components/buy-button";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { compareProducts } from "@/lib/api";
import { formatCurrency, formatOfferDisclosure } from "@/lib/utils";
import { useAppStore } from "@/store/app-store";

export default function ComparePage() {
  const productIds = useAppStore((state) => state.compareIds);
  const removeCompare = useAppStore((state) => state.removeCompare);
  const comparisonQuery = useQuery({
    queryKey: ["compare", productIds],
    queryFn: () => compareProducts(productIds),
    enabled: productIds.length > 0
  });
  const products = comparisonQuery.data?.products ?? [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-4xl font-semibold">Compare products side by side</h1>
        <p className="mt-2 text-muted-foreground">Your cart-like comparison list stays in local memory so you can add products from search or image search.</p>
      </div>
      {products.length === 0 ? (
        <Card className="p-8 text-center text-muted-foreground">Add up to four products from search results to unlock the comparison grid.</Card>
      ) : (
        <div className="overflow-x-auto rounded-[2rem] border border-border/70 bg-card/80">
          <table className="min-w-full divide-y divide-border/70 text-sm">
            <thead>
              <tr className="text-left">
                <th className="p-4">Product</th>
                <th className="p-4">Marketplace</th>
                <th className="p-4">Price</th>
                <th className="p-4">MRP</th>
                <th className="p-4">Discount</th>
                <th className="p-4">Rating</th>
                <th className="p-4">Delivery</th>
                <th className="p-4">Seller</th>
                <th className="p-4">Return</th>
                <th className="p-4">Warranty</th>
                <th className="p-4">Stock</th>
                <th className="p-4">Deal score</th>
                <th className="p-4">Action</th>
              </tr>
            </thead>
            <tbody>
              {products.map((product) => (
                <tr key={product.id} className="border-t border-border/70 align-top">
                  <td className="p-4">
                    <div className="flex min-w-56 gap-3">
                      <div className="relative h-16 w-16 overflow-hidden rounded-2xl">
                        <Image src={product.image_url} alt={product.canonical_title} fill className="object-cover" />
                      </div>
                      <div>
                        <div className="font-medium">{product.canonical_title}</div>
                        <div className="text-muted-foreground">{product.brand}</div>
                      </div>
                    </div>
                  </td>
                  <td className="p-4">{product.best_offer.marketplace}</td>
                  <td className="p-4 font-semibold">{formatCurrency(product.best_offer.price)}</td>
                  <td className="p-4">{formatCurrency(product.best_offer.mrp)}</td>
                  <td className="p-4">{product.best_offer.discount_percentage}%</td>
                  <td className="p-4">{product.best_offer.rating}</td>
                  <td className="p-4">{product.best_offer.delivery_time}</td>
                  <td className="p-4">{product.best_offer.seller_name}</td>
                  <td className="p-4">{product.best_offer.return_policy}</td>
                  <td className="p-4">{product.best_offer.warranty}</td>
                  <td className="p-4">{product.best_offer.stock_status}</td>
                  <td className="p-4">{Math.round(product.best_offer.deal?.deal_score ?? 0)}</td>
                  <td className="p-4">
                    <div className="flex flex-col gap-2">
                      <BuyButton
                        marketplace={product.best_offer.marketplace}
                        productId={product.id}
                        offerId={product.best_offer.id}
                        originalUrl={product.best_offer.product_url}
                        sourcePage="compare"
                        isDemoData={product.best_offer.is_demo_data}
                        label="Buy"
                      />
                      <Button size="sm" variant="outline" onClick={() => removeCompare(product.id)}>
                        Remove
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="mt-4 text-sm text-muted-foreground">Some links may be affiliate links. {products[0] ? formatOfferDisclosure(products[0].best_offer.is_demo_data) : "Final price, stock, and delivery should be verified on the marketplace listing before purchase."}</p>
    </div>
  );
}
