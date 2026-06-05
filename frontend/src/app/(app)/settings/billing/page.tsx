import { BillingSettingsPanel } from "@/features/billing/components/billing-settings-panel";

export default async function BillingSettingsPage({
  searchParams,
}: {
  searchParams?: Promise<{ checkout?: string }>;
}) {
  const params = (await searchParams) ?? {};

  return <BillingSettingsPanel checkoutState={params.checkout} />;
}
