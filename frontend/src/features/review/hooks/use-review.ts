"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { getDueReviewQueue, submitReviewAnswer } from "@/features/review/api/review-client";
import type { ReviewAnswerPayload } from "@/features/review/types";
import { queryKeys } from "@/lib/query/query-keys";

export function useReviewQueue() {
  return useQuery({
    queryKey: queryKeys.review,
    queryFn: getDueReviewQueue,
  });
}

export function useSubmitReviewAnswer() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (payload: ReviewAnswerPayload) => submitReviewAnswer(payload),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: queryKeys.review }),
        queryClient.invalidateQueries({ queryKey: queryKeys.flashcards }),
      ]);
    },
  });
}
