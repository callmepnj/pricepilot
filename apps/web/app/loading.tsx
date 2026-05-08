export default function Loading() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-16 lg:px-8">
      <div className="h-12 w-64 animate-pulse rounded-2xl bg-muted" />
      <div className="mt-6 grid gap-5 md:grid-cols-2 xl:grid-cols-3">
        {Array.from({ length: 6 }).map((_, index) => (
          <div key={index} className="h-[420px] animate-pulse rounded-[2rem] bg-muted" />
        ))}
      </div>
    </div>
  );
}
