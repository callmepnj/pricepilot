import React from "react";

import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { Footer } from "@/components/layout/footer";

vi.mock("next/link", () => ({
  default: ({ children }: { children: React.ReactNode }) => <>{children}</>
}));

describe("Footer", () => {
  it("renders affiliate disclosure", () => {
    render(<Footer />);
    expect(screen.getByText(/Some links may be affiliate links/i)).toBeInTheDocument();
  });
});
