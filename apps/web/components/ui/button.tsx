import * as React from "react";

import { cn } from "@/lib/utils";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "default" | "secondary" | "ghost" | "outline";
  size?: "default" | "sm" | "lg";
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "default", size = "default", ...props }, ref) => {
    return (
      <button
        className={cn(
          "inline-flex items-center justify-center rounded-full text-sm font-medium transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50",
          variant === "default" && "bg-primary px-5 py-2.5 text-primary-foreground shadow-sm hover:opacity-90",
          variant === "secondary" && "bg-secondary px-5 py-2.5 text-secondary-foreground hover:opacity-90",
          variant === "outline" && "border border-border bg-transparent px-5 py-2.5 text-foreground hover:bg-muted",
          variant === "ghost" && "px-4 py-2 text-muted-foreground hover:bg-muted hover:text-foreground",
          size === "sm" && "px-3 py-2 text-xs",
          size === "lg" && "px-6 py-3 text-base",
          className
        )}
        ref={ref}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";
