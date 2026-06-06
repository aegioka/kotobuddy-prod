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
