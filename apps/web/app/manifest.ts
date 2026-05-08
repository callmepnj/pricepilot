import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "DealLens AI",
    short_name: "DealLens",
    description: "AI-powered shopping search engine MVP",
    start_url: "/",
    display: "standalone",
    background_color: "#f8f6f1",
    theme_color: "#f59e0b",
    icons: []
  };
}
