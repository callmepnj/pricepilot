import React from "react";

import type { ProductSummary } from "@deallens/shared";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ProductCard } from "@/components/cards/product-card";

vi.mock("next/image", () => ({
  // eslint-disable-next-line @next/next/no-img-element
  default: (props: Record<string, unknown>) => <img alt={String(props.alt)} />
}));

vi.mock("next/link", () => ({
  default: ({ children }: { children: React.ReactNode }) => <>{children}</>
}));

vi.mock("@/lib/api", () => ({
  getSaved: vi.fn(async () => ({ items: [] })),
  generateAffiliateLink: vi.fn(async () => ({
    affiliate_url: "https://example.com/buy",
    original_url: "https://example.com/buy",
    marketplace: "amazon",
    mode: "no_affiliate",
    generated_at: new Date().toISOString()
  })),
  recordOutboundClick: vi.fn(async () => ({
    id: "click-1",
    marketplace: "amazon",
    product_id: "prod-1",
    offer_id: "offer-1",
    original_url: "https://example.com/buy",
    affiliate_url: "https://example.com/buy",
    source_page: "search",
    clicked_at: new Date().toISOString(),
    user_agent_hash: "ua",
    ip_hash: "ip",
    conversion_status: "clicked"
  }))
}));

const product: ProductSummary = {
  id: "prod-1",
  canonical_title: "Apple iPhone 15 128GB Black",
  brand: "Apple",
  model: "iPhone 15",
  category: "Electronics",
  subcategory: "Mobiles",
  description: "Flagship phone",
  image_url: "https://placehold.co/600x600",
  gallery_images: [],
  specifications: { Storage: "128GB" },
  tags: ["flagship"],
  ai_summary: "Strong value flagship.",
  disclosures: ["Final price on seller site."],
  similar_product_ids: [],
  alternative_product_ids: [],
  review_insights: {
    summary: "Great phone",
    pros: ["Camera"],
    cons: ["No charger"],
    trust_signal: "Strong"
  },
  price_history: [],
  best_offer: {
    id: "offer-1",
    product_id: "prod-1",
    marketplace: "amazon",
    marketplace_product_id: "amz-1",
    title_on_marketplace: "iPhone",
    product_url: "https://example.com/buy",
    affiliate_url: null,
    price: 70999,
    mrp: 79900,
    discount_amount: 8901,
    discount_percentage: 11.14,
    rating: 4.6,
    review_count: 5000,
    seller_name: "Appario",
    seller_rating: 4.7,
    seller_trust_score: 90,
    availability: "in_stock",
    stock_status: "In stock",
    delivery_time: "1 day",
    delivery_fee: 0,
    return_policy: "7-day return",
    warranty: "1 year manufacturer warranty",
    currency: "INR",
    pincode: null,
    last_checked_at: new Date().toISOString(),
    badges: ["Best Overall Deal"],
    deal: {
      deal_score: 91,
      label: "Best Overall Deal",
      explanation: "Strong",
      price_score: 90,
      rating_score: 92,
      review_confidence: 80,
      delivery_score: 85,
      seller_score: 90,
      return_policy_score: 92,
      warranty_score: 90,
      price_history_score: 88
    },
    data_source: "mock",
    last_updated_label: "Updated a few minutes ago",
    is_demo_data: true
  },
  offers: []
};

describe("ProductCard", () => {
  beforeEach(() => {
    const queryClient = new QueryClient();
    render(
      <QueryClientProvider client={queryClient}>
        <ProductCard product={product} />
      </QueryClientProvider>
    );
  });

  it("renders product title and marketplace data", () => {
    expect(screen.getByText("Apple iPhone 15 128GB Black")).toBeInTheDocument();
    expect(screen.getByText("amazon")).toBeInTheDocument();
    expect(screen.getByText(/Updated a few minutes ago/)).toBeInTheDocument();
  });

  it("renders compare, save, alert, and buy actions", () => {
    expect(screen.getByRole("button", { name: /compare/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /save/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /price alert/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /buy now/i })).toBeInTheDocument();
  });
});
