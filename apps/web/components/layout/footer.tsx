import Link from "next/link";

export function Footer() {
  return (
    <footer className="border-t border-border/60 bg-background">
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 text-sm text-muted-foreground lg:grid-cols-3 lg:px-8">
        <div>
          <div className="font-display text-base font-semibold text-foreground">DealLens AI</div>
          <p className="mt-2">
            Compliant shopping intelligence built around official APIs, partner feeds, mock connectors, and transparent deal scoring.
          </p>
        </div>
        <div>
          <div className="font-medium text-foreground">Docs</div>
          <div className="mt-2 flex flex-col gap-2">
            <Link href="/admin">Admin Dashboard</Link>
            <Link href="/agent-state">Agent State</Link>
            <Link href="/affiliate-disclosure">Affiliate Disclosure</Link>
            <Link href="/data-source-disclaimer">Data Source Disclaimer</Link>
            <Link href="/privacy-policy">Privacy Policy</Link>
            <Link href="/terms-and-conditions">Terms and Conditions</Link>
            <Link href="/about">About</Link>
            <Link href="/contact">Contact</Link>
          </div>
        </div>
        <div>
          <div className="font-medium text-foreground">Compliance</div>
          <p className="mt-2">
            No scraping or anti-bot bypassing. Marketplace integrations are modular and designed for official or licensed access paths.
          </p>
          <p className="mt-3 text-xs">
            Some links may be affiliate links. If you purchase through them, we may earn a commission at no extra cost to you. Prices, stock, ratings, delivery, and final offers may change on the marketplace listing. Demo/mock offers must be verified against a live merchant listing before purchase.
          </p>
        </div>
      </div>
    </footer>
  );
}
