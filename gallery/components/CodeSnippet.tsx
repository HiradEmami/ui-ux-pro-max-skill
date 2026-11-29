"use client";

import { ClipboardFeedback, useClipboardFeedback } from "./ClipboardFeedback";

interface CodeSnippetProps {
  code: string;
  label?: string;
}

export function CodeSnippet({ code, label }: CodeSnippetProps) {
  const { copy, feedback } = useClipboardFeedback();

  return (
    <div className="relative group">
      {label && (
        <span className="text-[10px] font-medium text-gray-400 uppercase tracking-wider">
          {label}
        </span>
      )}
      <pre className="mt-1 p-3 text-xs bg-gray-50 dark:bg-gray-900 rounded-lg overflow-x-auto scrollbar-thin font-mono text-gray-700 dark:text-gray-300 leading-relaxed">
        {code}
      </pre>
      <button
        type="button"
        onClick={() => copy(code)}
        className="absolute top-2 right-2 p-1.5 rounded-md bg-gray-200/80 dark:bg-gray-700/80 text-gray-500 dark:text-gray-400 opacity-0 group-hover:opacity-100 focus:opacity-100 transition-opacity hover:bg-gray-300 dark:hover:bg-gray-600"
        aria-label={label ? `Copy ${label}` : "Copy code"}
        title="Copy to clipboard"
      >
        {feedback?.status === "copied" ? (
          <svg className="w-3.5 h-3.5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        ) : (
          <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
          </svg>
        )}
      </button>
      <ClipboardFeedback feedback={feedback} label="Code to copy" />
    </div>
  );
}
