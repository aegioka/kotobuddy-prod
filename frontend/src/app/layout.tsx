import type { Metadata } from "next";
import type { ReactNode } from "react";
import { QueryProvider } from "@/lib/query/query-provider";
import "./globals.css";

export const metadata: Metadata = {
  title: "Kotobuddy",
  description: "Turn any Japanese text into an interactive reading and review workflow.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <QueryProvider>{children}</QueryProvider>
      </body>
    </html>
  );
}
