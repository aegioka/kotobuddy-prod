"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  createFlashcard,
  deleteAllFlashcards,
  deleteFlashcard,
  getFlashcards,
} from "@/features/flashcards/api/flashcards-client";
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

export function useDeleteFlashcard() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (flashcardId: string) => deleteFlashcard(flashcardId),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.flashcards }),
        queryClient.invalidateQueries({ queryKey: queryKeys.review }),
      ]);
    },
  });
}

export function useDeleteAllFlashcards() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteAllFlashcards,
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.flashcards }),
        queryClient.invalidateQueries({ queryKey: queryKeys.review }),
      ]);
    },
  });
}
