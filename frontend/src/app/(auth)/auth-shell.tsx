export function AuthShell({
  title,
  subtitle,
}: {
  title: string;
  subtitle: string;
}) {
  return (
    <main className="auth-shell">
      <section className="auth-shell__card">
        <p className="app-shell__eyebrow">Account access</p>
        <h1 className="auth-shell__title">{title}</h1>
        <p className="auth-shell__subtitle">{subtitle}</p>
      </section>
    </main>
  );
}
