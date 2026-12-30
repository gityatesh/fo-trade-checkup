import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "F&O Trade Check-up",
  description: "See your risk before you place an options trade.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}