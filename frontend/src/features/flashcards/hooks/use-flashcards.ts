"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { createFlashcard, getFlashcards } from "@/features/flashcards/api/flashcards-client";
import type { CreateFlashcardPayload } from "@/features/flashcards/types";
import { queryKeys } from "@/lib/query/query-keys";

export function useFlashcards() {
  return useQuery({
    queryKey: queryKeys.flashcards,
    queryFn: getFlashcards,
    staleTime: 30_000,
    refetchOnWindowFocus: false,
  });
}

export function useCreateFlashcard() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: CreateFlashcardPayload) => createFlashcard(payload),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: queryKeys.flashcards });
    },
  });
}
