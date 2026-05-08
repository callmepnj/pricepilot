"use client";

import { useQuery } from "@tanstack/react-query";

import { ProductCard } from "@/components/cards/product-card";
import { Card } from "@/components/ui/card";
import { compareProducts, getSaved } from "@/lib/api";

export default function SavedPage() {
  const savedQuery = useQuery({
    queryKey: ["saved"],
    queryFn: getSaved
  });
  const productsQuery = useQuery({
    queryKey: ["saved-products", savedQuery.data?.items.map((item) => item.product_id) ?? []],
    queryFn: () => compareProducts(savedQuery.data?.items.map((item) => item.product_id) ?? []),
    enabled: Boolean(savedQuery.data?.items.length)
  });
  const products = productsQuery.data?.products ?? [];

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-4xl font-semibold">Saved products</h1>
        <p className="mt-2 text-muted-foreground">Your lightweight wishlist stays focused on products and avoids storing unnecessary sensitive data.</p>
      </div>
      {products.length === 0 ? (
        <Card className="p-8 text-center text-muted-foreground">Save a product from search or product pages to build your shortlist.</Card>
      ) : (
        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      )}
    </div>
  );
}
