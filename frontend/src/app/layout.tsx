import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AlphaDesk — AI-Powered Options Premium Selling",
  description:
    "A team of AI analysts collaboratively identify undervalued stocks and find premium cash-secured put selling opportunities. Animated trading floor with live discussions.",
  keywords: ["options", "put selling", "AI", "stocks", "trading", "premium", "cash secured puts"],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
