import React from "react";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ThemeProvider } from "next-themes";
import { describe, expect, it } from "vitest";

import { ThemeToggle } from "@/components/layout/theme-toggle";

describe("ThemeToggle", () => {
  it("renders and toggles theme button", async () => {
    const user = userEvent.setup();
    render(
      <ThemeProvider attribute="class">
        <QueryClientProvider client={new QueryClient()}>
          <ThemeToggle />
        </QueryClientProvider>
      </ThemeProvider>
    );
    const button = screen.getByRole("button", { name: /toggle theme/i });
    expect(button).toBeInTheDocument();
    await user.click(button);
    expect(button).toBeInTheDocument();
  });
});
