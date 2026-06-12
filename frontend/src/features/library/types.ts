import type { ReaderToken } from "@/features/reader/types";

export type Folder = {
  id: string;
  name: string;
  createdAt: string;
  textCount: number;
};

export type SavedText = {
  id: string;
  title: string;
  createdAt: string;
  folderId: string | null;
  folderName: string | null;
  tokenCount: number;
};

export type SavedTextListResponse = {
  items: SavedText[];
};

export type SavedTextDetail = {
  id: string;
  title: string;
  text: string;
  createdAt: string;
  folderId: string | null;
  folderName: string | null;
  tokens: ReaderToken[];
};

export type DeleteSavedTextResponse = {
  status: "deleted";
  id: string;
  folderId: string | null;
};

export type DeleteFolderMode = "preserve_texts" | "delete_texts";

export type DeleteFolderResponse = {
  status: "deleted";
  id: string;
  mode: DeleteFolderMode;
  unfolderedTextCount: number;
  deletedTextCount: number;
};

export type FolderListResponse = {
  items: Folder[];
};

export type CreateSavedTextPayload = {
  title: string;
  text: string;
  folderId?: string | null;
  newFolderName?: string | null;
  tokens: Array<{
    surface: string;
    lemma: string;
    reading: string | null;
    partOfSpeech: string;
    definition: string | null;
    startIndex: number;
    endIndex: number;
  }>;
};

export type CreateFolderPayload = {
  name: string;
};
