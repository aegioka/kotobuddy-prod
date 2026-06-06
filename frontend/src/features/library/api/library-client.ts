import { httpClient } from "@/lib/api-client/http-client";

import type {
  CreateFolderPayload,
  CreateSavedTextPayload,
  Folder,
  FolderListResponse,
  SavedText,
  SavedTextListResponse,
} from "@/features/library/types";

export function getSavedTexts() {
  return httpClient<SavedTextListResponse>("/texts");
}

export function getFolders() {
  return httpClient<FolderListResponse>("/folders");
}

export function createFolder(payload: CreateFolderPayload) {
  return httpClient<Folder>("/folders", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function createSavedText(payload: CreateSavedTextPayload) {
  return httpClient<SavedText>("/texts", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
