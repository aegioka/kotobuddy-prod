import { httpClient } from "@/lib/api-client/http-client";

import type {
  CreateSavedTextPayload,
  SavedText,
  SavedTextListResponse,
} from "@/features/library/types";

export function getSavedTexts() {
  return httpClient<SavedTextListResponse>("/texts");
}

export function createSavedText(payload: CreateSavedTextPayload) {
  return httpClient<SavedText>("/texts", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
