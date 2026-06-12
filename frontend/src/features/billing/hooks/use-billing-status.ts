"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  cancelBillingAccess,
  createCheckoutSession,
  createCustomerPortalSession,
  getBillingStatus,
  startTrial,
} from "@/features/billing/api/billing-client";
import { queryKeys } from "@/lib/query/query-keys";

export function useBillingStatus() {
  return useQuery({
    queryKey: queryKeys.billing,
    queryFn: getBillingStatus,
    staleTime: 30_000,
    refetchOnWindowFocus: false,
  });
}

export function useStartTrial() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: startTrial,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: queryKeys.billing });
    },
  });
}

export function useCancelBillingAccess() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: cancelBillingAccess,
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: queryKeys.billing });
    },
  });
}

export function useCreateCheckoutSession() {
  return useMutation({
    mutationFn: createCheckoutSession,
  });
}

export function useCreateCustomerPortalSession() {
  return useMutation({
    mutationFn: createCustomerPortalSession,
  });
}
