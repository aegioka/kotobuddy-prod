"use client";

import { useMutation, useQuery } from "@tanstack/react-query";

import { getAccountSettings } from "@/features/account/api/account-client";
import { requestPasswordReset } from "@/features/auth/api/auth-client";
import { queryKeys } from "@/lib/query/query-keys";

export function useAccountSettings() {
  return useQuery({
    queryKey: queryKeys.account,
    queryFn: getAccountSettings,
    staleTime: 30_000,
    refetchOnWindowFocus: false,
  });
}

export function useRequestPasswordResetForCurrentUser() {
  return useMutation({
    mutationFn: (email: string) => requestPasswordReset({ email }),
  });
}
