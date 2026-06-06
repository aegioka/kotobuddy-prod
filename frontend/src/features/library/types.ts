export type Folder = {
  id: string;
  name: string;
  textCount: number;
};

export type SavedText = {
  id: string;
  title: string;
  createdAt: string;
  tokenCount: number;
};

export type SavedTextListResponse = {
  items: SavedText[];
};

export type CreateSavedTextPayload = {
  title: string;
  text: string;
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
