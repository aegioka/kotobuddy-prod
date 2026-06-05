import { AuthShell } from "../auth-shell";
import { LocalAuthForm } from "@/features/auth/components/local-auth-form";

export default async function RegisterPage({
  searchParams,
}: {
  searchParams?: Promise<{ redirectTo?: string; oauthError?: string }>;
}) {
  const params = (await searchParams) ?? {};

  return (
    <AuthShell
      title="Start your trial"
      subtitle="Create your account to move from the public walkthrough into the real study workspace."
    >
      <LocalAuthForm
        mode="register"
        redirectTo={params.redirectTo}
        oauthError={params.oauthError}
      />
    </AuthShell>
  );
}
