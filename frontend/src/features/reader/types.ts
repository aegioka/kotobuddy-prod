export type ReaderToken = {
  id: string;
  surface: string;
  lemma: string;
  reading: string | null;
  lemmaReading: string | null;
  partOfSpeech: string;
  definition: string | null;
  startIndex: number;
  endIndex: number;
};

export type ReaderAnalysis = {
  sessionId: string;
  text: string;
  tokens: ReaderToken[];
};
