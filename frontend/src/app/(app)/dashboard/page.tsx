import { DashboardCard } from "@/components/dashboard/dashboard-card";

const cards = [
  {
    title: "Reader",
    description: "Paste fresh text, analyze it, and move straight into study mode.",
    href: "/reader",
    meta: "Start here",
  },
  {
    title: "Library",
    description: "Browse saved texts and keep chapters grouped by folder.",
    href: "/library",
    meta: "Your archive",
  },
  {
    title: "Review",
    description: "Return to due flashcards without leaving the reading workflow behind.",
    href: "/review",
    meta: "Today",
  },
];

export default function DashboardPage() {
  return (
    <main>
      <p className="app-shell__eyebrow">Dashboard</p>
      <h1>Pick up where your Japanese reading left off.</h1>
      <p className="page-copy">
        This will become the signed-in home for quick entry into reading,
        review, saved texts, and account controls.
      </p>
      <section className="dashboard-grid">
        {cards.map((card) => (
          <DashboardCard key={card.href} {...card} />
        ))}
      </section>
    </main>
  );
}
