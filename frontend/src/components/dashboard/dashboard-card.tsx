import Link from "next/link";

type DashboardCardProps = {
  title: string;
  description: string;
  href: string;
  meta: string;
};

export function DashboardCard({
  title,
  description,
  href,
  meta,
}: DashboardCardProps) {
  return (
    <Link className="dashboard-card" href={href}>
      <p className="dashboard-card__meta">{meta}</p>
      <h2 className="dashboard-card__title">{title}</h2>
      <p className="dashboard-card__description">{description}</p>
      <span className="dashboard-card__cta">Open</span>
    </Link>
  );
}
