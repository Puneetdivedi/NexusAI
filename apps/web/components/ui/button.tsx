import * as React from "react";

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement>;

// Minimal shadcn/ui-style button.
export function Button({ className = "", ...props }: ButtonProps) {
  return (
    <button
      className={
        "inline-flex items-center justify-center rounded-md bg-primary px-4 py-2 " +
        "text-sm font-medium text-white transition-opacity hover:opacity-90 " +
        "disabled:pointer-events-none disabled:opacity-50 " +
        className
      }
      {...props}
    />
  );
}
