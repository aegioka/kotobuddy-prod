import type { ReactNode } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/marketing/site-header";

export default function MarketingLayout({
  children,
}: Readonly<{ children: ReactNode }>) {
  return (
    <>
      <SiteHeader />
      {children}
      <footer className="marketing-footer">
        <div className="page-shell marketing-footer__inner">
          <div>
            <p className="app-shell__eyebrow">Kotobuddy</p>
            <p className="marketing-footer__copy">
              A calmer way to turn real Japanese text into something readable,
              saveable, and worth reviewing.
            </p>
          </div>
          <nav className="marketing-footer__nav" aria-label="Footer">
            <Link href="/pricing">Pricing</Link>
            <Link href="/demo">Walkthrough</Link>
            <Link href="/login">Log in</Link>
            <Link href="/register">Start trial</Link>
          </nav>
        </div>
      </footer>
    </>
  );
}
