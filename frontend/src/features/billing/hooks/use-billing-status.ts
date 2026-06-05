"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { getBillingStatus, startTrial } from "@/features/billing/api/billing-client";
import { queryKeys } from "@/lib/query/query-keys";

export function useBillingStatus() {
  return useQuery({
    queryKey: queryKeys.billing,
    queryFn: getBillingStatus,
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
