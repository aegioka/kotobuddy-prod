export type ReviewRating = "again" | "hard" | "good" | "easy";

export type ReviewCard = {
  id: string;
  lemma: string;
  surface: string;
  reading: string | null;
  partOfSpeech: string;
  definition: string | null;
  sourceTextId: string | null;
  sourceTitle: string | null;
  dueAt: string | null;
  lastReviewedAt: string | null;
  intervalDays: number;
  easeFactor: number;
  reviewCount: number;
  lapses: number;
  createdAt: string;
};

export type ReviewQueueResponse = {
  dueCount: number;
  items: ReviewCard[];
};

export type ReviewAnswerPayload = {
  flashcardId: string;
  response: ReviewRating;
};

export type ReviewAnswerResponse = {
  flashcard: ReviewCard;
  reviewedAt: string;
};
