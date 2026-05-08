"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bookmark } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { deleteSaved, getSaved, saveProduct } from "@/lib/api";
import { useAppStore } from "@/store/app-store";

export function SavedButton({ productId }: { productId: string }) {
  const queryClient = useQueryClient();
  const setSaved = useAppStore((state) => state.setSaved);
  const savedQuery = useQuery({
    queryKey: ["saved"],
    queryFn: getSaved
  });
  const existing = savedQuery.data?.items.find((item) => item.product_id === productId);
  const mutation = useMutation({
    mutationFn: async () => {
      if (existing) {
        await deleteSaved(existing.id);
        return { saved: false };
      }
      await saveProduct(productId);
      return { saved: true };
    },
    onSuccess: (result) => {
      setSaved(productId, result.saved);
      toast.success(result.saved ? "Saved to wishlist" : "Removed from wishlist");
      queryClient.invalidateQueries({ queryKey: ["saved"] });
    }
  });
  const isSaved = Boolean(existing);
  return (
    <Button variant={isSaved ? "secondary" : "outline"} size="sm" onClick={() => mutation.mutate()}>
      <Bookmark className="mr-2 h-4 w-4" />
      Save
    </Button>
  );
}
