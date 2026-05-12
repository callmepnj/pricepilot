import { expect, test } from "@playwright/test";

const product = {
  id: "prod-iphone-15-128-black",
  canonical_title: "Apple iPhone 15 128GB Black",
  brand: "Apple",
  model: "iPhone 15",
  category: "Electronics",
  subcategory: "Mobiles",
  description: "Flagship phone",
  image_url: "https://placehold.co/600x600/0f172a/f8fafc?text=iPhone+15",
  gallery_images: [],
  specifications: { Storage: "128GB" },
  tags: ["flagship"],
  ai_summary: "Great phone.",
  disclosures: ["Final price on marketplace listing."],
  similar_product_ids: [],
  alternative_product_ids: [],
  review_insights: {
    summary: "Great",
    pros: ["Camera"],
    cons: ["No charger"],
    trust_signal: "Strong"
  },
  price_history: [{ captured_at: new Date().toISOString(), price: 70999, mrp: 79900 }],
  best_offer: {
    id: "offer-prod-iphone-15-128-black-amazon",
    product_id: "prod-iphone-15-128-black",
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

test("home and public legal pages load", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "DealLens AI" })).toBeVisible();

  await page.goto("/privacy-policy");
  await expect(page.getByRole("heading", { name: "Privacy Policy" })).toBeVisible();

  await page.goto("/affiliate-disclosure");
  await expect(page.getByRole("heading", { name: "Affiliate Disclosure" })).toBeVisible();
});

test("search returns mocked product cards and compare page shows selection", async ({ page }) => {
  await page.route("http://localhost:8000/api/search", async (route) => {
    await route.fulfill({
      json: {
        query_id: "trace-1",
        normalized_query: {
          raw_query: "iPhone 15 128GB black",
          intent: "product_search",
          location_required: false,
          marketplace_preference: []
        },
        products: [product],
        facets: { marketplaces: ["amazon"], brands: ["Apple"], categories: ["Electronics"] },
        agent_trace_id: "trace-1",
        partial_failures: [],
        recommendation: { highlights: [], reasoning: "Best result." },
        disclosures: ["Prices may change."]
      }
    });
  });
  await page.route("http://localhost:8000/api/saved", async (route) => {
    if (route.request().method() === "GET") {
      await route.fulfill({ json: { items: [] } });
      return;
    }
    await route.fulfill({ json: { id: "saved-1", product_id: product.id, created_at: new Date().toISOString() } });
  });

  await page.goto("/search");
  await expect(page.getByText("Apple iPhone 15 128GB Black")).toBeVisible();
  await page.getByRole("button", { name: "Compare" }).click();
  await page.goto("/compare");
  await expect(page.getByText("Compare products side by side")).toBeVisible();
});

test("product page shows disclosure with mocked API", async ({ page }) => {
  await page.route("http://localhost:8000/api/product/**", async (route) => {
    await route.fulfill({ json: product });
  });
  await page.route("http://localhost:8000/api/price-history/**", async (route) => {
    await route.fulfill({
      json: {
        product_id: product.id,
        current_price: 70999,
        lowest_price_7_days: 69999,
        lowest_price_30_days: 69999,
        lowest_price_90_days: 69999,
        average_price_30_days: 71999,
        highest_price_30_days: 73999,
        price_drop_percentage: 4.05,
        price_volatility: 4000,
        is_good_time_to_buy: true,
        fake_discount_risk: "low",
        recommendation: "Buy now",
        price_history: [{ captured_at: new Date().toISOString(), price: 70999, mrp: 79900 }]
      }
    });
  });
  await page.route("http://localhost:8000/api/saved", async (route) => {
    if (route.request().method() === "GET") {
      await route.fulfill({ json: { items: [] } });
      return;
    }
    await route.fulfill({ json: { id: "saved-1", product_id: product.id, created_at: new Date().toISOString() } });
  });

  await page.goto(`/product/${product.id}`);
  await expect(page.getByText(/Final price and availability should be verified on the marketplace listing before purchase\./)).toBeVisible();
});
