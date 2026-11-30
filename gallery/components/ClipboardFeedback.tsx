"use client";

import { useEffect, useRef, useState } from "react";

interface Feedback {
  status: "copied" | "failed";
  value: string;
  index: number;
}

export function useClipboardFeedback() {
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const attempt = useRef(0);
  const timer = useRef<ReturnType<typeof setTimeout>>();

  useEffect(() => () => {
    attempt.current++;
    clearTimeout(timer.current);
  }, []);

  async function copy(value: string, index = 0) {
    const current = ++attempt.current;
    clearTimeout(timer.current);
    setFeedback(null);

    try {
      await navigator.clipboard.writeText(value);
    } catch {
      if (current === attempt.current) setFeedback({ status: "failed", value, index });
      return;
    }

    if (current !== attempt.current) return;
    setFeedback({ status: "copied", value, index });
    timer.current = setTimeout(() => setFeedback(null), 2000);
  }

  return { copy, feedback };
}

export function ClipboardFeedback({ feedback, label }: { feedback: Feedback | null; label: string }) {
  const failed = feedback?.status === "failed";

  return (
    <>
      <p role="status" className={failed ? "mt-2 text-xs text-gray-700 dark:text-gray-300" : "sr-only"}>
        {failed
          ? "Could not copy automatically. Select and copy the text below."
          : feedback?.status === "copied" ? "Copied to clipboard." : ""}
      </p>
      {failed && (
        <label className="mt-1 block text-xs font-medium text-gray-700 dark:text-gray-300">
          {label}
          <textarea
            readOnly
            rows={2}
            value={feedback.value}
            onFocus={(event) => event.currentTarget.select()}
            className="mt-1 block w-full rounded-md border border-gray-300 bg-white px-2 py-1 font-mono dark:border-gray-600 dark:bg-gray-900"
          />
        </label>
      )}
    </>
  );
}
