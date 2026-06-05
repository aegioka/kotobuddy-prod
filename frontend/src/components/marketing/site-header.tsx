import Link from "next/link";

import { ButtonLink } from "@/components/ui/button-link";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="site-header__brand-block">
        <Link className="site-header__brand" href="/">
          Kotobuddy
        </Link>
        <p className="site-header__tag">Your Japanese text, turned into study.</p>
      </div>
      <nav className="site-header__nav" aria-label="Primary">
        <Link href="/demo">Demo</Link>
        <Link href="/pricing">Pricing</Link>
        <Link href="/login">Log in</Link>
        <ButtonLink href="/register" variant="secondary">
          Start trial
        </ButtonLink>
      </nav>
    </header>
  );
}
