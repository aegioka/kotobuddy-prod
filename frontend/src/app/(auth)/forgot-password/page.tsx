import { AuthShell } from "../auth-shell";
import { ForgotPasswordForm } from "@/features/auth/components/forgot-password-form";

export default function ForgotPasswordPage() {
  return (
    <AuthShell
      title="Reset password"
      subtitle="Request a fresh reset link for your local Kotobuddy password."
    >
      <ForgotPasswordForm />
    </AuthShell>
  );
}
