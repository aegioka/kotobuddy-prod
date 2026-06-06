import { httpClient } from "@/lib/api-client/http-client";

import type {
  ReviewAnswerPayload,
  ReviewAnswerResponse,
  ReviewQueueResponse,
} from "@/features/review/types";

export function getDueReviewQueue() {
  return httpClient<ReviewQueueResponse>("/reviews/due");
}

export function submitReviewAnswer(payload: ReviewAnswerPayload) {
  return httpClient<ReviewAnswerResponse>("/reviews/answer", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
