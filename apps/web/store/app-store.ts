"use client";

import type { ProductSummary } from "@deallens/shared";
import { create } from "zustand";
import { persist } from "zustand/middleware";

type SearchSnapshot = {
  query: string;
  traceId: string;
  resultCount: number;
  createdAt: string;
};

type AppState = {
  compareIds: string[];
  savedProductIds: string[];
  recentlyViewed: string[];
  searchHistory: SearchSnapshot[];
  adminToken: string | null;
  addCompare: (id: string) => void;
  removeCompare: (id: string) => void;
  setSaved: (id: string, saved: boolean) => void;
  addViewed: (id: string) => void;
  addSearchSnapshot: (item: SearchSnapshot) => void;
  setAdminToken: (token: string | null) => void;
  clearMemory: () => void;
};

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      compareIds: [],
      savedProductIds: [],
      recentlyViewed: [],
      searchHistory: [],
      adminToken: null,
      addCompare: (id) =>
        set((state) => ({
          compareIds: state.compareIds.includes(id) ? state.compareIds : [...state.compareIds, id].slice(-4)
        })),
      removeCompare: (id) => set((state) => ({ compareIds: state.compareIds.filter((item) => item !== id) })),
      setSaved: (id, saved) =>
        set((state) => ({
          savedProductIds: saved
            ? state.savedProductIds.includes(id)
              ? state.savedProductIds
              : [...state.savedProductIds, id]
            : state.savedProductIds.filter((item) => item !== id)
        })),
      addViewed: (id) =>
        set((state) => ({
          recentlyViewed: [id, ...state.recentlyViewed.filter((item) => item !== id)].slice(0, 12)
        })),
      addSearchSnapshot: (item) =>
        set((state) => ({
          searchHistory: [item, ...state.searchHistory].slice(0, 20)
        })),
      setAdminToken: (token) => set({ adminToken: token }),
      clearMemory: () => set({ compareIds: [], savedProductIds: [], recentlyViewed: [], searchHistory: [] })
    }),
    {
      name: "deallens-app-store"
    }
  )
);

export function mapSavedProducts(products: ProductSummary[], savedIds: string[]) {
  return products.filter((product) => savedIds.includes(product.id));
}
