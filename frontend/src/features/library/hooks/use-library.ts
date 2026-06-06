"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { createSavedText, getSavedTexts } from "@/features/library/api/library-client";
import type { CreateSavedTextPayload } from "@/features/library/types";
import { queryKeys } from "@/lib/query/query-keys";

export function useSavedTexts() {
  return useQuery({
    queryKey: queryKeys.library,
    queryFn: getSavedTexts,
  });
}

export function useCreateSavedText() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: CreateSavedTextPayload) => createSavedText(payload),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: queryKeys.library });
    },
  });
}
