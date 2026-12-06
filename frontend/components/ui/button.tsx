import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-lg text-sm font-medium transition-all duration-200 cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:pointer-events-none disabled:opacity-50 active:scale-[0.98]",
  {
    variants: {
      variant: {
        default:
          "bg-primary text-primary-foreground shadow-[0_0_20px_-4px_hsl(var(--primary)/0.5)] hover:bg-primary/90 hover:shadow-[0_0_28px_-4px_hsl(var(--primary)/0.65)]",
        gradient:
          "bg-[linear-gradient(100deg,hsl(var(--brand-1)),hsl(var(--brand-2))_50%,hsl(var(--brand-3)))] bg-[length:200%_auto] text-white shadow-[0_0_30px_-6px_hsl(var(--primary)/0.7)] hover:bg-[position:100%_center] hover:shadow-[0_0_40px_-6px_hsl(var(--primary)/0.85)]",
        outline:
          "border border-border bg-background/50 backdrop-blur hover:bg-accent hover:text-accent-foreground hover:border-primary/40",
        ghost: "hover:bg-accent hover:text-accent-foreground",
        secondary: "bg-secondary text-secondary-foreground hover:bg-secondary/80",
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 px-3",
        lg: "h-12 px-6 text-base",
        xl: "h-14 px-8 text-base",
        icon: "h-10 w-10",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => (
    <button
      className={cn(buttonVariants({ variant, size, className }))}
      ref={ref}
      {...props}
    />
  )
);
Button.displayName = "Button";

export { Button, buttonVariants };
