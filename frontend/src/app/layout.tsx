
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Remit | International Money Transfers",
  description: "Your money. Across borders. Made simple."
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
