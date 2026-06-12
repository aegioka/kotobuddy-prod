import { httpClient } from "@/lib/api-client/http-client";

import type {
  CreateFolderPayload,
  CreateSavedTextPayload,
  DeleteFolderMode,
  DeleteFolderResponse,
  DeleteSavedTextResponse,
  Folder,
  FolderListResponse,
  SavedTextDetail,
  SavedText,
  SavedTextListResponse,
} from "@/features/library/types";

export function getSavedTexts(folderId?: string) {
  const query = folderId ? `?folderId=${encodeURIComponent(folderId)}` : "";
  return httpClient<SavedTextListResponse>(`/texts${query}`);
}

export function getFolders() {
  return httpClient<FolderListResponse>("/folders");
}

export function getSavedText(textId: string) {
  return httpClient<SavedTextDetail>(`/texts/${textId}`);
}

export function deleteFolder(folderId: string, mode: DeleteFolderMode) {
  const query = `?mode=${encodeURIComponent(mode)}`;
  return httpClient<DeleteFolderResponse>(`/folders/${folderId}${query}`, {
    method: "DELETE",
  });
}

export function deleteSavedText(textId: string) {
  return httpClient<DeleteSavedTextResponse>(`/texts/${textId}`, {
    method: "DELETE",
  });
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
