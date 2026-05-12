"use client";

import { useMutation } from "@tanstack/react-query";
import { ImageUp, LoaderCircle, ScanSearch } from "lucide-react";
import Image from "next/image";
import { useEffect, useMemo, useState } from "react";
import { toast } from "sonner";

import { ProductCard } from "@/components/cards/product-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { imageSearch } from "@/lib/api";

export default function ImageSearchPage() {
  const [file, setFile] = useState<File | null>(null);
  const preview = useMemo(() => (file ? URL.createObjectURL(file) : null), [file]);

  useEffect(() => {
    return () => {
      if (preview) {
        URL.revokeObjectURL(preview);
      }
    };
  }, [preview]);

  const mutation = useMutation({
    mutationFn: async () => {
      if (!file) {
        throw new Error("Select an image first");
      }
      const formData = new FormData();
      formData.append("image", file);
      return imageSearch(formData);
    }
  });

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 lg:px-8">
      <div className="mb-6">
        <h1 className="font-display text-4xl font-semibold">Find products by image</h1>
        <p className="mt-2 text-muted-foreground">
          Upload a product photo to simulate OCR, category detection, visual matching, and marketplace ranking.
        </p>
      </div>
      <div className="grid gap-6 xl:grid-cols-[420px,1fr]">
        <Card className="space-y-5 p-6">
          <label className="flex min-h-72 cursor-pointer flex-col items-center justify-center rounded-[2rem] border border-dashed border-border/80 bg-muted/40 p-6 text-center">
            <ImageUp className="mb-4 h-10 w-10 text-muted-foreground" />
            <div className="font-display text-xl font-semibold">Drag and drop or click to upload</div>
            <div className="mt-2 text-sm text-muted-foreground">Supports JPG, PNG, and WebP up to 5 MB.</div>
            <input
              type="file"
              accept="image/png,image/jpeg,image/webp"
              className="hidden"
              onChange={(event) => {
                const candidate = event.target.files?.[0] ?? null;
                if (!candidate) {
                  setFile(null);
                  return;
                }
                const allowedTypes = ["image/png", "image/jpeg", "image/webp"];
                if (!allowedTypes.includes(candidate.type)) {
                  toast.error("Unsupported file type. Use JPG, PNG, or WebP.");
                  event.target.value = "";
                  setFile(null);
                  return;
                }
                if (candidate.size > 5 * 1024 * 1024) {
                  toast.error("Image exceeds the 5 MB limit.");
                  event.target.value = "";
                  setFile(null);
                  return;
                }
                setFile(candidate);
              }}
            />
          </label>
          {preview ? (
            <div className="relative aspect-square overflow-hidden rounded-[2rem]">
              <Image src={preview} alt="Preview" fill className="object-cover" />
            </div>
          ) : null}
          <Button className="w-full" onClick={() => mutation.mutate()} disabled={!file || mutation.isPending}>
            {mutation.isPending ? <LoaderCircle className="mr-2 h-4 w-4 animate-spin" /> : <ScanSearch className="mr-2 h-4 w-4" />}
            Run image search
          </Button>
          <div className="rounded-[2rem] bg-muted/50 p-4 text-sm text-muted-foreground">
            Voice search and barcode scan are intentionally marked as later-phase placeholders in the MVP. Uploaded images are used only to process this search flow and related agent trace diagnostics.
          </div>
        </Card>
        <div className="space-y-6">
          {mutation.data ? (
            <>
              <Card className="grid gap-4 p-6 md:grid-cols-4">
                <div>
                  <div className="text-sm text-muted-foreground">Detected category</div>
                  <div className="mt-1 font-semibold">{mutation.data.detected_category}</div>
                </div>
                <div>
                  <div className="text-sm text-muted-foreground">Detected brand</div>
                  <div className="mt-1 font-semibold">{mutation.data.detected_brand ?? "Not certain"}</div>
                </div>
                <div>
                  <div className="text-sm text-muted-foreground">OCR text</div>
                  <div className="mt-1 font-semibold">{mutation.data.detected_text ?? "No text found"}</div>
                </div>
                <div>
                  <div className="text-sm text-muted-foreground">Confidence</div>
                  <div className="mt-1 font-semibold">{Math.round(mutation.data.confidence * 100)}%</div>
                </div>
              </Card>
              <div>
                <div className="mb-4 flex items-center justify-between">
                  <h2 className="font-display text-2xl font-semibold">Similar products</h2>
                  <Badge tone="accent">Visual similarity</Badge>
                </div>
                <div className="grid gap-5 md:grid-cols-2">
                  {mutation.data.similar_products.map((product) => (
                    <ProductCard key={product.id} product={product} />
                  ))}
                </div>
              </div>
              <div>
                <div className="mb-4 flex items-center justify-between">
                  <h2 className="font-display text-2xl font-semibold">Marketplace offers</h2>
                  <Badge tone="success">Exact and close matches</Badge>
                </div>
                <div className="grid gap-5 md:grid-cols-2">
                  {mutation.data.marketplace_results.map((product) => (
                    <ProductCard key={product.id} product={product} />
                  ))}
                </div>
              </div>
            </>
          ) : (
            <Card className="space-y-3 p-8 text-center">
              <div className="font-display text-2xl font-semibold">Upload an image to unlock visual search</div>
              <p className="text-muted-foreground">
                The current MVP simulates image embeddings, OCR, brand inference, and marketplace query generation using compliant mock pipelines.
              </p>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
