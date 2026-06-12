import Link from "next/link";
import type { ReactNode } from "react";

import { LogoutButton } from "@/features/auth/components/logout-button";
import { routes } from "@/lib/constants/routes";

const links = [
  ["Dashboard", "/dashboard"],
  ["Reader", "/reader"],
  ["Library", "/library"],
  ["Flashcards", "/flashcards"],
  ["Review", "/review"],
  ["Settings", "/settings/account"],
] as const;

export default function AppLayout({
  children,
}: Readonly<{ children: ReactNode }>) {
  return (
    <div className="app-shell">
      <aside className="app-shell__sidebar">
        <p className="app-shell__eyebrow">Authenticated app</p>
        <Link className="app-shell__brand" href={routes.landing}>
          Kotobuddy
        </Link>
        <nav className="app-shell__nav">
          {links.map(([label, href]) => (
            <Link key={href} href={href}>
              {label}
            </Link>
          ))}
        </nav>
        <div className="app-shell__actions">
          <LogoutButton className="button-link button-link--secondary app-shell__logout" />
        </div>
      </aside>
      <div className="app-shell__content">{children}</div>
    </div>
  );
}
