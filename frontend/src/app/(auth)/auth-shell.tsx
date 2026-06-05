import type { ReactNode } from "react";

export function AuthShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children?: ReactNode;
}) {
  return (
    <main className="auth-shell">
      <section className="auth-shell__card">
        <p className="app-shell__eyebrow">Account access</p>
        <h1 className="auth-shell__title">{title}</h1>
        <p className="auth-shell__subtitle">{subtitle}</p>
        {children}
      </section>
    </main>
  );
}
