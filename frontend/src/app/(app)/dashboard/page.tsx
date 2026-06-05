import { DashboardAccessPanel } from "@/features/billing/components/dashboard-access-panel";

export default async function DashboardPage({
  searchParams,
}: {
  searchParams?: Promise<{ redirectTo?: string }>;
}) {
  const params = (await searchParams) ?? {};

  return <DashboardAccessPanel redirectTo={params.redirectTo} />;
}
