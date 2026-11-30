"use client";

import { ClipboardFeedback, useClipboardFeedback } from "./ClipboardFeedback";

interface ColorPaletteProps {
  colors: string[];
}

export function ColorPalette({ colors }: ColorPaletteProps) {
  const { copy, feedback } = useClipboardFeedback();

  if (colors.length === 0) return null;

  // Show at most 8 colors
  const displayed = colors.slice(0, 8);

  return (
    <div>
      <div className="flex items-center gap-1.5">
        {displayed.map((color, i) => (
          <div key={`${color}-${i}`} className="group relative">
            <button
              type="button"
              onClick={() => copy(color, i)}
              className="w-6 h-6 rounded-full border border-gray-200 dark:border-gray-700 transition-transform hover:scale-125 focus:outline-none focus:ring-2 focus:ring-blue-400"
              style={{ backgroundColor: color }}
              aria-label={`Copy ${color}`}
              title={color}
            />
            <div aria-hidden="true" className="absolute bottom-full left-1/2 -translate-x-1/2 mb-1 px-1.5 py-0.5 text-[10px] font-mono bg-gray-900 text-white rounded opacity-0 group-hover:opacity-100 group-focus-within:opacity-100 pointer-events-none transition-opacity whitespace-nowrap z-10">
              {feedback?.status === "copied" && feedback.index === i ? "Copied!" : color}
            </div>
          </div>
        ))}
        {colors.length > 8 && (
          <span className="text-xs text-gray-400">+{colors.length - 8}</span>
        )}
      </div>
      <ClipboardFeedback feedback={feedback} label="Color to copy" />
    </div>
  );
}
