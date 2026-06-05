import { AuthShell } from "../auth-shell";
import { LocalAuthForm } from "@/features/auth/components/local-auth-form";

export default async function LoginPage({
  searchParams,
}: {
  searchParams?: Promise<{ redirectTo?: string }>;
}) {
  const params = (await searchParams) ?? {};

  return (
    <AuthShell
      title="Welcome back"
      subtitle="Sign in to continue into your saved reading, review, and study routes."
    >
      <LocalAuthForm mode="login" redirectTo={params.redirectTo} />
    </AuthShell>
  );
}
