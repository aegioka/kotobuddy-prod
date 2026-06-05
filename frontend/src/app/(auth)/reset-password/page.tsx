import { AuthShell } from "../auth-shell";
import { ResetPasswordForm } from "@/features/auth/components/reset-password-form";

export default async function ResetPasswordPage({
  searchParams,
}: {
  searchParams?: Promise<{ token?: string }>;
}) {
  const params = (await searchParams) ?? {};

  return (
    <AuthShell
      title="Choose a new password"
      subtitle="Your reset token will be verified by the backend before the password is replaced."
    >
      <ResetPasswordForm token={params.token} />
    </AuthShell>
  );
}
