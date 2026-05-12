export const legalPages = {
  "privacy-policy": {
    title: "Privacy Policy",
    content: `DealLens AI / PricePro is a product discovery and comparison platform. This MVP may collect the data needed to operate search, comparison, saved products, price alerts, contact support, admin access, outbound click attribution, and agent trace diagnostics.

Data we may collect:
- Search queries, filters, pincode inputs, and search history.
- Uploaded product images for image-search requests.
- Saved products, compare selections, and recently viewed products stored in local app state or browser storage.
- Price alert details you submit, including email and phone fields when provided.
- Contact form submissions.
- Admin authentication tokens stored for demo/admin access.
- Agent trace data, connector logs, bot runs, and system diagnostics tied to your session.
- Outbound click events, referral context, and hashed IP or hashed user-agent values for audit and abuse prevention.

How we use data:
- To return search results, comparison views, and alerts.
- To improve ranking quality, trace failures, and connector reliability.
- To measure outbound traffic and affiliate-readiness status.
- To maintain security, rate limiting, and operational logging.

We do not sell personal data. We avoid storing unnecessary sensitive information, and the MVP is designed to prefer demo data, hashed identifiers, and minimal retention where practical.

Cookies, local storage, and analytics:
- The app may use local storage for theme preference, recently viewed items, compare selections, saved products, and demo admin session state.
- Analytics and operational logs may be used to understand usage and troubleshoot issues.

Your rights:
- You may request deletion of submitted contact messages or non-sensitive stored shopping data that can be tied to your account or session.
- You may stop using saved products and alerts at any time and can clear local browser storage directly.

Security:
- Secrets belong in environment variables.
- Raw IP storage is avoided in outbound click telemetry where hashing is available.
- We do not intentionally collect payment details in this MVP.

If you have a privacy or deletion request, contact: support@deallens.ai`
  },
  "terms-and-conditions": {
    title: "Terms and Conditions",
    content: `DealLens AI / PricePro is an informational shopping search and comparison service. It is not the seller, merchant of record, or checkout provider in this MVP.

Platform scope:
- We help users compare products across supported marketplaces and data sources.
- We may show mock/demo results, partner-feed placeholders, or no-affiliate links depending on connector mode.
- Final price, stock, warranty, delivery, and return terms must be verified on the marketplace or merchant listing before purchase.

Important limitations:
- We do not guarantee the lowest price.
- We do not guarantee product availability or delivery windows.
- AI summaries, deal scores, and recommendations are informational signals and may be incomplete or incorrect.
- Rankings can rely on a mix of price, seller trust, ratings, delivery, returns, and available source data.

User responsibilities:
- Verify important product details before buying.
- Use the platform lawfully and do not attempt abuse, scraping, credential attacks, or reverse-engineering of restricted systems.
- Do not upload unlawful, harmful, or infringing content.

Affiliate and outbound links:
- Some links may be affiliate links.
- Sponsored placements, if introduced, must be labeled clearly.
- Purchases happen on third-party seller or marketplace properties, and their terms apply.

Liability:
- DealLens AI is provided on an as-is, as-available basis for product discovery and comparison.
- We are not liable for third-party seller conduct, inventory changes, price changes, or marketplace policy changes.

Questions or grievances can be sent to: support@deallens.ai`
  },
  "affiliate-disclosure": {
    title: "Affiliate Disclosure",
    content: `Some outbound links on DealLens AI / PricePro may be affiliate links. If you purchase through an eligible affiliate link, we may earn a commission at no extra cost to you.

Important notes:
- Many connectors in this MVP currently run in mock or no-affiliate mode.
- Some marketplace clicks may be normal outbound links without commission tracking.
- Affiliate status does not guarantee a higher rank. Ranking should continue to reflect the scoring and filtering logic unless a placement is explicitly labeled as sponsored.
- Sponsored placements, when supported, must be labeled clearly.
- Purchases are completed on the seller or marketplace site, not on DealLens AI.
- Marketplace terms, affiliate network terms, and seller policies apply to the final transaction.`
  },
  "data-source-disclaimer": {
    title: "Data Source Disclaimer",
    content: `Product data shown in DealLens AI / PricePro may come from official APIs, affiliate APIs, approved partner feeds, merchant uploads, manual CSV imports, licensed providers, or demo/mock data used for development and review.

Please verify before purchase:
- Prices may change.
- Availability may change.
- Delivery windows may change by pincode or service area.
- Ratings and review counts may change.
- Return policy and warranty terms may differ across sellers.
- Quick-commerce inventory can change rapidly.

Where mock/demo data is shown, it is illustrative and should not be treated as a live merchant quote.

Use the last-updated timestamps and marketplace mode indicators as guidance, and verify final details on the marketplace listing before purchase.`
  },
  about: {
    title: "About DealLens AI",
    content: `DealLens AI / PricePro is building an advanced AI shopping search experience for comparing products across supported marketplaces, partner feeds, merchant uploads, and demo connectors.

The current demo focuses on:
- Search by product text with image-search MVP support.
- Transparent deal scoring and comparison views.
- Affiliate-safe outbound links and click tracking.
- Bot traces, admin diagnostics, and compliance-first connector architecture.

This is still an MVP:
- Real marketplace API coverage is incomplete.
- Some categories and offers are powered by mock/demo data.
- Production persistence can be expanded beyond the in-memory demo mode as deployment matures.`
  }
} as const;
