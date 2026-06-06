import { httpClient } from "@/lib/api-client/http-client";

import type { ReaderAnalysis } from "@/features/reader/types";

export function analyzeReaderText(text: string) {
  return httpClient<ReaderAnalysis>("/reader/analyze", {
    method: "POST",
    body: JSON.stringify({ text }),
  });
}
