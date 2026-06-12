export type Flashcard = {
  id: string;
  lemma: string;
  surface: string;
  reading: string | null;
  partOfSpeech: string;
  definition: string | null;
  sourceTextId: string | null;
  sourceTitle: string | null;
  dueAt: string | null;
  createdAt: string;
};

export type FlashcardListResponse = {
  items: Flashcard[];
};

export type CreateFlashcardPayload = {
  lemma: string;
  surface: string;
  reading: string | null;
  partOfSpeech: string;
  definition: string | null;
  sourceTextId?: string | null;
  sourceTitle?: string | null;
};

export type DeleteFlashcardResponse = {
  status: "deleted";
  id: string;
};

export type DeleteAllFlashcardsResponse = {
  status: "deleted_all";
  count: number;
};
