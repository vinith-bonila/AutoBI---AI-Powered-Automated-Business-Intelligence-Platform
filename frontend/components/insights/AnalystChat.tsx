"use client";

/**
 * AI Data Analyst — a multi-step agent chat panel.
 *
 * Unlike "Ask your data" (a single computed answer), the analyst plans an
 * investigation: it chooses analysis tools, reads each computed result, and
 * drills deeper until it can answer. Every figure is computed in DuckDB — the
 * model decides what to run and never invents a number. Each answer shows the
 * conclusion, the key findings, and the full, transparent reasoning trace.
 */

import { useEffect, useRef, useState } from "react";

import { api, ApiError } from "@/lib/api";
import type { AgentAnswer, AgentStep, FilterValue } from "@/types";
import { formatCellValue } from "@/lib/format";
import { Badge, Spinner, cn } from "@/components/ui";

interface Message {
  id: string;
  role: "user" | "assistant";
  text: string;
  answer?: AgentAnswer;
  error?: boolean;
}

const SUGGESTIONS = [
  "Why did the key metric change over time?",
  "Which segment is underperforming, and why?",
  "What's driving the top category's results?",
  "Compare the best and worst groups.",
];

export function AnalystChat({
  open,
  onClose,
  datasetId,
  filters,
  aiEnabled,
}: {
  open: boolean;
  onClose: () => void;
  datasetId: string;
  filters: FilterValue[];
  aiEnabled: boolean;
}) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, busy]);

  async function ask(question: string) {
    const trimmed = question.trim();
    if (!trimmed || busy) return;
    setInput("");
    setMessages((prev) => [...prev, { id: `u_${Date.now()}`, role: "user", text: trimmed }]);
    setBusy(true);
    try {
      const answer = await api.analyst(datasetId, trimmed, filters);
      setMessages((prev) => [
        ...prev,
        { id: `a_${Date.now()}`, role: "assistant", text: answer.answer, answer },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `a_${Date.now()}`,
          role: "assistant",
          text:
            err instanceof ApiError
              ? err.message
              : "I couldn't analyse that. Try rephrasing the question.",
          error: true,
        },
      ]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      {open ? (
        <div className="fixed inset-0 z-40 bg-black/20" onClick={onClose} aria-hidden="true" />
      ) : null}

      <aside
        className={cn(
          "fixed right-0 top-0 z-50 flex h-full w-[480px] max-w-[95vw] flex-col border-l border-[var(--color-hairline)] bg-[var(--color-surface)] shadow-xl transition-transform duration-300",
          open ? "translate-x-0" : "translate-x-full",
        )}
        aria-hidden={!open}
      >
        <header className="flex items-center justify-between border-b border-[var(--color-hairline)] px-5 py-4">
          <div className="flex items-center gap-2">
            <span
              className="flex h-8 w-8 items-center justify-center rounded-lg text-white"
              style={{ backgroundColor: "var(--color-accent)" }}
              aria-hidden="true"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                <path d="M4 19V10m5 9V5m5 14v-6m5 6V8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
              </svg>
            </span>
            <div>
              <h2 className="text-base font-semibold text-[var(--color-ink)]">AI Data Analyst</h2>
              <p className="text-xs text-[var(--color-ink-muted)]">
                {aiEnabled
                  ? "Plans a multi-step analysis; every figure is computed"
                  : "AI is off — answers from the deterministic engine"}
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="flex h-8 w-8 items-center justify-center rounded-lg text-[var(--color-ink-muted)] hover:bg-[var(--color-plane)]"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path d="M18 6 6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
            </svg>
          </button>
        </header>

        <div ref={scrollRef} className="scroll-thin flex-1 space-y-4 overflow-y-auto px-5 py-5">
          {messages.length === 0 ? (
            <div className="space-y-4">
              <p className="text-sm text-[var(--color-ink-secondary)]">
                Ask an open-ended question. The analyst will run several analyses, drill into
                the data, and explain what it found — with every number computed, not guessed.
              </p>
              <div className="space-y-1.5">
                <p className="text-xs font-medium text-[var(--color-ink-muted)]">Try:</p>
                {SUGGESTIONS.map((suggestion) => (
                  <button
                    key={suggestion}
                    type="button"
                    onClick={() => ask(suggestion)}
                    className="block w-full rounded-lg border border-[var(--color-hairline)] px-3 py-2 text-left text-sm text-[var(--color-ink-secondary)] transition-colors hover:border-[var(--color-accent)] hover:text-[var(--color-ink)]"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((message) =>
              message.role === "user" ? (
                <div key={message.id} className="flex justify-end">
                  <div className="max-w-[85%] rounded-2xl rounded-tr-sm bg-[var(--color-accent)] px-3.5 py-2 text-sm text-white">
                    {message.text}
                  </div>
                </div>
              ) : (
                <AssistantMessage key={message.id} message={message} />
              ),
            )
          )}
          {busy ? (
            <div className="flex items-center gap-2 text-sm text-[var(--color-ink-muted)]">
              <Spinner className="text-[var(--color-accent)]" /> Analysing…
            </div>
          ) : null}
        </div>

        <form
          onSubmit={(event) => {
            event.preventDefault();
            ask(input);
          }}
          className="border-t border-[var(--color-hairline)] p-4"
        >
          <div className="flex items-end gap-2">
            <textarea
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  ask(input);
                }
              }}
              rows={1}
              placeholder="Ask the analyst a question…"
              className="scroll-thin max-h-28 flex-1 resize-none rounded-lg border border-[var(--color-hairline)] bg-[var(--color-plane)] px-3 py-2 text-sm text-[var(--color-ink)] outline-none focus:border-[var(--color-accent)]"
            />
            <button
              type="submit"
              disabled={busy || !input.trim()}
              aria-label="Send"
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-[var(--color-accent)] text-white transition-colors hover:bg-[var(--color-accent-hover)] disabled:opacity-40"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                <path d="M4 12h15m0 0-6-6m6 6-6 6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            </button>
          </div>
        </form>
      </aside>
    </>
  );
}

function AssistantMessage({ message }: { message: Message }) {
  const answer = message.answer;

  return (
    <div className="space-y-2.5">
      <div
        className={cn(
          "max-w-[92%] rounded-2xl rounded-tl-sm px-3.5 py-2.5 text-sm",
          message.error
            ? "bg-[color-mix(in_oklab,var(--color-critical)_10%,transparent)] text-[var(--color-critical)]"
            : "bg-[var(--color-plane)] text-[var(--color-ink)]",
        )}
      >
        {message.text}
        {answer?.ai_used ? (
          <Badge tone="accent" className="ml-2 align-middle">
            AI
          </Badge>
        ) : null}
      </div>

      {answer?.key_findings?.length ? (
        <ul className="ml-1 space-y-1">
          {answer.key_findings.map((finding, index) => (
            <li
              key={index}
              className="flex gap-2 text-[13px] text-[var(--color-ink-secondary)]"
            >
              <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--color-accent)]" aria-hidden="true" />
              <span>{finding}</span>
            </li>
          ))}
        </ul>
      ) : null}

      {answer?.steps?.length ? (
        <details className="ml-1 rounded-xl border border-[var(--color-hairline)] bg-[var(--color-surface)]">
          <summary className="cursor-pointer select-none px-3 py-2 text-xs font-medium text-[var(--color-ink-muted)] hover:text-[var(--color-ink)]">
            How the analyst worked this out · {answer.steps_taken} step
            {answer.steps_taken === 1 ? "" : "s"}
          </summary>
          <ol className="space-y-2 px-3 pb-3">
            {answer.steps.map((step, index) => (
              <StepRow key={index} step={step} index={index + 1} />
            ))}
          </ol>
        </details>
      ) : null}

      {answer?.warning ? (
        <p className="ml-1 text-[11px] text-[var(--color-ink-muted)]">{answer.warning}</p>
      ) : null}
    </div>
  );
}

function StepRow({ step, index }: { step: AgentStep; index: number }) {
  return (
    <li
      className={cn(
        "rounded-lg border p-2.5",
        step.ok
          ? "border-[var(--color-hairline)] bg-[var(--color-plane)]"
          : "border-[color-mix(in_oklab,var(--color-critical)_30%,transparent)] bg-[color-mix(in_oklab,var(--color-critical)_8%,transparent)]",
      )}
    >
      <div className="mb-1 flex items-center gap-2">
        <span className="text-[10px] font-semibold text-[var(--color-ink-muted)]">{index}</span>
        <code className="rounded bg-[var(--color-surface)] px-1.5 py-0.5 text-[11px] text-[var(--color-ink)]">
          {step.tool}
        </code>
        {!step.ok ? <Badge tone="critical">retried</Badge> : null}
      </div>
      {step.rationale ? (
        <p className="mb-1 text-[11px] italic text-[var(--color-ink-muted)]">{step.rationale}</p>
      ) : null}
      <p className="text-[12px] text-[var(--color-ink-secondary)]">
        {step.ok ? step.summary : step.error}
      </p>
      {step.ok && step.rows?.length && step.columns?.length ? (
        <div className="scroll-thin mt-2 max-h-40 overflow-auto rounded-md border border-[var(--color-hairline)]">
          <table className="w-full text-left text-[11px]">
            <thead className="sticky top-0 bg-[var(--color-surface)]">
              <tr>
                {step.columns.map((col) => (
                  <th key={col} className="px-2 py-1 font-semibold text-[var(--color-ink-muted)]">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {step.rows.slice(0, 8).map((row, rowIndex) => (
                <tr key={rowIndex} className="border-t border-[var(--color-hairline)]">
                  {step.columns.map((col) => (
                    <td key={col} className="px-2 py-1 text-[var(--color-ink)]">
                      {formatCellValue(row[col])}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </li>
  );
}
