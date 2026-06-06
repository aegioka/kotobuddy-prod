import { httpClient } from "@/lib/api-client/http-client";

import type {
  CreateFlashcardPayload,
  Flashcard,
  FlashcardListResponse,
} from "@/features/flashcards/types";

export function getFlashcards() {
  return httpClient<FlashcardListResponse>("/cards");
}

export function createFlashcard(payload: CreateFlashcardPayload) {
  return httpClient<Flashcard>("/cards", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
