"use client";

import { useRouter } from "next/navigation";
import { useTransition } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";

import { logoutLocalSession } from "@/features/auth/api/auth-client";
import { routes } from "@/lib/constants/routes";
import { queryKeys } from "@/lib/query/query-keys";

type LogoutButtonProps = {
  className: string;
  label?: string;
};

export function LogoutButton({
  className,
  label = "Log out",
}: LogoutButtonProps) {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [isRedirecting, startTransition] = useTransition();
  const logoutMutation = useMutation({
    mutationFn: logoutLocalSession,
    onSuccess: async () => {
      await Promise.all([
        queryClient.removeQueries({ queryKey: queryKeys.account }),
        queryClient.removeQueries({ queryKey: queryKeys.billing }),
        queryClient.removeQueries({ queryKey: queryKeys.library }),
        queryClient.removeQueries({ queryKey: queryKeys.flashcards }),
        queryClient.removeQueries({ queryKey: queryKeys.review }),
      ]);
      queryClient.clear();
      startTransition(() => {
        router.replace(routes.landing);
        router.refresh();
      });
    },
  });

  return (
    <button
      className={className}
      disabled={logoutMutation.isPending || isRedirecting}
      onClick={() => {
        void logoutMutation.mutateAsync();
      }}
      type="button"
    >
      {logoutMutation.isPending || isRedirecting ? "Logging out..." : label}
    </button>
  );
}
