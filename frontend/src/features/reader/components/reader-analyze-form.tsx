"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";

import { analyzeReaderText } from "@/features/reader/api/reader-client";
import { saveReaderSession } from "@/features/reader/lib/session-storage";
import { ApiClientError } from "@/lib/api-client/errors";

export function ReaderAnalyzeForm() {
  const router = useRouter();
  const [text, setText] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setErrorMessage(null);

    try {
      const analysis = await analyzeReaderText(text);
      saveReaderSession(analysis);
      router.push(`/reader/${analysis.sessionId}`);
    } catch (error) {
      if (error instanceof ApiClientError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("Something went wrong while analyzing the passage.");
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form className="reader-form" onSubmit={handleSubmit}>
      <label htmlFor="reader-input">Japanese text</label>
      <textarea
        className="reader-input"
        id="reader-input"
        placeholder="Paste Japanese text to begin."
        rows={12}
        value={text}
        onChange={(event) => {
          setText(event.target.value);
        }}
      />
      {errorMessage ? <p className="auth-form__error">{errorMessage}</p> : null}
      <div className="hero__actions">
        <button className="auth-submit" disabled={isSubmitting} type="submit">
          {isSubmitting ? "Analyzing..." : "Analyze text"}
        </button>
      </div>
    </form>
  );
}
