import { httpClient } from "@/lib/api-client/http-client";

import type {
  CreateFlashcardPayload,
  DeleteAllFlashcardsResponse,
  DeleteFlashcardResponse,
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

export function deleteFlashcard(flashcardId: string) {
  return httpClient<DeleteFlashcardResponse>(`/cards/${flashcardId}`, {
    method: "DELETE",
  });
}

export function deleteAllFlashcards() {
  return httpClient<DeleteAllFlashcardsResponse>("/cards", {
    method: "DELETE",
  });
}
