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
  resolveAffiliateLink: vi.fn(async () => ({
    success: true,
    clicked_url: "https://example.com/buy?tag=pricepilot05f-21",
    original_url: "https://example.com/buy",
    affiliate_url: "https://example.com/buy?tag=pricepilot05f-21",
    affiliate_network: "Amazon Associates",
    marketplace: "amazon",
    mode: "amazon_associates",
    reason: "Amazon tag applied"
  })),
  recordOutboundClick: vi.fn(async () => ({
    id: "click-1",
    success: true,
    redirect_url: "https://example.com/buy?tag=pricepilot05f-21",
    marketplace: "amazon",
    product_id: "prod-1",
    offer_id: "offer-1",
    original_url: "https://example.com/buy",
    affiliate_url: "https://example.com/buy?tag=pricepilot05f-21",
    clicked_url: "https://example.com/buy?tag=pricepilot05f-21",
    affiliate_network: "Amazon Associates",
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
    is_demo_data: true,
    price_verified: false,
    rating_verified: false,
    stock_verified: false,
    price_label: "Demo price",
    rating_label: "Demo rating",
    source_label: "Mock/demo data",
    verification_source: "mock"
  },
  offers: [],
  similarity_score: 0.94,
  accuracy_score: 0.92,
  confidence: 0.92,
  match_label: "Likely Match",
  rejection_reason: null,
  ranking_reason: "Likely Match: accuracy 0.92",
  image_verified: true,
  image_source: "approved_placeholder",
  price_source: "mock"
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
    expect(screen.getByText("Likely Match")).toBeInTheDocument();
    expect(screen.getByText("Demo price")).toBeInTheDocument();
  });

  it("renders compare, save, alert, and buy actions", () => {
    expect(screen.getByRole("button", { name: /^compare$/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /save/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /price alert/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /view on amazon/i })).toBeInTheDocument();
  });
});
