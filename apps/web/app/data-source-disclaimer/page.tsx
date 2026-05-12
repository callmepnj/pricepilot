import { legalPages } from "@/lib/legal-pages";

export default async function DataSourceDisclaimerPage() {
  const page = legalPages["data-source-disclaimer"];
  return (
    <div className="mx-auto max-w-4xl px-4 py-12 lg:px-8">
      <h1 className="font-display text-4xl font-semibold">{page.title}</h1>
      <div className="mt-4 whitespace-pre-line text-base leading-8 text-muted-foreground">{page.content}</div>
    </div>
  );
}
