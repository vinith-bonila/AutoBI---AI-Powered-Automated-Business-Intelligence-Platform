"use client";

/**
 * Export menu.
 *
 * Data-level exports (cleaned CSV, Excel, config, semantic model, report,
 * data dictionary) are plain downloads from the backend. Image exports (PNG,
 * PDF) are rendered client-side from the live dashboard DOM so they capture
 * exactly what the user customised.
 */

import { useEffect, useRef, useState } from "react";

import { api } from "@/lib/api";
import type { DashboardConfig } from "@/lib/dashboardConfig";
import { Button, cn } from "@/components/ui";
import { exportDashboardImage, exportDashboardPdf } from "@/lib/exportImage";

interface ExportMenuProps {
  datasetId: string;
  config: DashboardConfig;
  captureRef: React.RefObject<HTMLElement | null>;
  title: string;
}

const DATA_EXPORTS: { kind: string; label: string; hint: string }[] = [
  { kind: "cleaned-csv", label: "Cleaned CSV", hint: "The transformed dataset" },
  { kind: "excel", label: "Excel workbook", hint: "KPIs, data, dictionary" },
  { kind: "report", label: "Analysis report", hint: "Markdown summary" },
  { kind: "data-dictionary", label: "Data dictionary", hint: "Columns & roles" },
  { kind: "semantic-model", label: "Semantic model", hint: "Tool-agnostic JSON" },
];

const BI_EXPORTS: { kind: string; label: string; hint: string }[] = [
  { kind: "powerbi-project", label: "Power BI Project", hint: ".pbip — TMDL model (zip)" },
  { kind: "tableau-tds", label: "Tableau data source", hint: ".tds — field metadata" },
  { kind: "looker-lkml", label: "Looker view", hint: ".lkml — dimensions & measures" },
];

export function ExportMenu({ datasetId, config, captureRef, title }: ExportMenuProps) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState<string | null>(null);
  // The Power BI project is a folder zipped up, so it needs a word of
  // explanation before the download rather than after it goes wrong.
  const [guideOpen, setGuideOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function onDown(event: MouseEvent) {
      if (ref.current && !ref.current.contains(event.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, []);

  function downloadData(kind: string) {
    // A hidden anchor triggers the browser's own download for the file the API
    // streams back with a Content-Disposition header.
    const link = document.createElement("a");
    link.href = api.exportUrl(datasetId, kind);
    link.rel = "noopener";
    document.body.appendChild(link);
    link.click();
    link.remove();
    setOpen(false);
  }

  function downloadConfig() {
    // The client config (theme, layout, ordering, custom charts) is the live
    // one, so it is serialised here rather than fetched from the server.
    const blob = new Blob([JSON.stringify(config, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${slug(title)}_dashboard_config.json`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    setOpen(false);
  }

  async function downloadImage(kind: "png" | "pdf") {
    if (!captureRef.current) return;
    setBusy(kind);
    try {
      if (kind === "png") {
        await exportDashboardImage(captureRef.current, `${slug(title)}.png`);
      } else {
        await exportDashboardPdf(captureRef.current, `${slug(title)}.pdf`);
      }
    } catch (err) {
      console.error("Image export failed", err);
    } finally {
      setBusy(null);
      setOpen(false);
    }
  }

  return (
    <div ref={ref} className="relative">
      <Button variant="secondary" onClick={() => setOpen((v) => !v)}>
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none">
          <path
            d="M12 3v12m0 0 4-4m-4 4-4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        Export
      </Button>

      {open ? (
        <div className="absolute right-0 top-full z-40 mt-1.5 w-64 rounded-lg border border-[var(--color-hairline)] bg-[var(--color-surface)] p-1.5 shadow-lg">
          <p className="px-2 py-1 text-[10px] font-semibold uppercase tracking-wide text-[var(--color-ink-muted)]">
            Dashboard
          </p>
          <ExportRow
            label="PNG image"
            hint="Snapshot of this view"
            busy={busy === "png"}
            onClick={() => downloadImage("png")}
          />
          <ExportRow
            label="PDF"
            hint="Printable dashboard"
            busy={busy === "pdf"}
            onClick={() => downloadImage("pdf")}
          />
          <ExportRow
            label="Dashboard config"
            hint="Reloadable JSON"
            onClick={downloadConfig}
          />

          <div className="my-1 h-px bg-[var(--color-hairline)]" />
          <p className="px-2 py-1 text-[10px] font-semibold uppercase tracking-wide text-[var(--color-ink-muted)]">
            Data
          </p>
          {DATA_EXPORTS.map((item) => (
            <ExportRow
              key={item.kind}
              label={item.label}
              hint={item.hint}
              onClick={() => downloadData(item.kind)}
            />
          ))}

          <div className="my-1 h-px bg-[var(--color-hairline)]" />
          <p className="px-2 py-1 text-[10px] font-semibold uppercase tracking-wide text-[var(--color-ink-muted)]">
            BI tools
          </p>
          {BI_EXPORTS.map((item) => (
            <ExportRow
              key={item.kind}
              label={item.label}
              hint={item.hint}
              onClick={() => {
                if (item.kind === "powerbi-project") {
                  setOpen(false);
                  setGuideOpen(true);
                } else {
                  downloadData(item.kind);
                }
              }}
            />
          ))}
        </div>
      ) : null}

      {guideOpen ? (
        <PowerBiGuide
          onClose={() => setGuideOpen(false)}
          onDownload={() => downloadData("powerbi-project")}
        />
      ) : null}
    </div>
  );
}

/**
 * Pre-download instructions for the Power BI project.
 *
 * A .pbip is a folder of files, not a single document, so it arrives zipped.
 * Opening the .pbip from inside the zip viewer extracts only that one file and
 * Power BI then fails with "Required artifact is missing ... definition.pbism",
 * which is the one mistake worth heading off before the download starts.
 */
function PowerBiGuide({
  onClose,
  onDownload,
}: {
  onClose: () => void;
  onDownload: () => void;
}) {
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);

  const steps: { title: string; body: string }[] = [
    {
      title: "Download the project",
      body: "A .zip containing the Power BI project folder and your cleaned CSV.",
    },
    {
      title: "Extract it first",
      body: "Right-click the zip → “Extract All…”. Don’t open the .pbip from inside the zip — Windows unpacks only that one file and Power BI reports a missing artifact.",
    },
    {
      title: "Open the .pbip file",
      body: "In the extracted folder, double-click the .pbip. Power BI Desktop opens the model and the report together.",
    },
    {
      title: "Press Refresh",
      body: "Home → Refresh, once. A .pbip stores the model definition rather than a copy of the data, so the first open always loads the schema and rows this way.",
    },
    {
      title: "Your dashboard is ready",
      body: "KPI cards, charts, slicers and the records table are already built, across three pages.",
    },
  ];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="pbi-guide-title"
    >
      <div className="absolute inset-0 bg-black/40" onClick={onClose} aria-hidden="true" />
      <div className="relative z-10 flex max-h-[90vh] w-full max-w-lg flex-col overflow-hidden rounded-2xl border border-[var(--color-hairline)] bg-[var(--color-surface)] shadow-2xl">
        <header className="flex items-start justify-between gap-3 border-b border-[var(--color-hairline)] px-5 py-4">
          <div>
            <h2
              id="pbi-guide-title"
              className="text-base font-semibold text-[var(--color-ink)]"
            >
              Open in Power BI Desktop
            </h2>
            <p className="mt-0.5 text-xs text-[var(--color-ink-muted)]">
              {steps.length} steps, about a minute.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[var(--color-ink-muted)] hover:bg-[var(--color-plane)]"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path d="M18 6 6 18M6 6l12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
            </svg>
          </button>
        </header>

        <div className="flex-1 overflow-y-auto px-5 py-4">
          <ol className="space-y-3.5">
            {steps.map((step, index) => (
              <li key={step.title} className="flex gap-3">
                <span
                  className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold text-white"
                  style={{ backgroundColor: "var(--color-accent)" }}
                  aria-hidden="true"
                >
                  {index + 1}
                </span>
                <span className="min-w-0">
                  <span className="block text-sm font-medium text-[var(--color-ink)]">
                    {step.title}
                  </span>
                  <span className="block text-[13px] leading-relaxed text-[var(--color-ink-secondary)]">
                    {step.body}
                  </span>
                </span>
              </li>
            ))}
          </ol>

          <p className="mt-4 rounded-lg border border-[var(--color-hairline)] bg-[var(--color-plane)] px-3 py-2.5 text-[12px] leading-relaxed text-[var(--color-ink-secondary)]">
            <strong className="font-medium text-[var(--color-ink)]">
              Nothing to configure.
            </strong>{" "}
            The rows travel inside the model, so that one Refresh just works —
            no CSV to place, no file paths to repair. The cleaned CSV is in the
            zip as a copy, not something the model depends on.
          </p>
          <p className="mt-2 text-[12px] leading-relaxed text-[var(--color-ink-muted)]">
            Needs a recent Power BI Desktop (PBIP support). Histogram and
            heatmap tiles are left out — Power BI has no equivalent visual.
          </p>
        </div>

        <footer className="flex items-center justify-end gap-2 border-t border-[var(--color-hairline)] px-5 py-3.5">
          <Button variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button
            onClick={() => {
              onDownload();
              onClose();
            }}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none">
              <path
                d="M12 3v12m0 0 4-4m-4 4-4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            Download project
          </Button>
        </footer>
      </div>
    </div>
  );
}

function ExportRow({
  label,
  hint,
  onClick,
  busy,
}: {
  label: string;
  hint: string;
  onClick: () => void;
  busy?: boolean;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={busy}
      className={cn(
        "flex w-full items-center justify-between gap-2 rounded-md px-2.5 py-2 text-left transition-colors hover:bg-[var(--color-plane)] disabled:opacity-60",
      )}
    >
      <span>
        <span className="block text-sm text-[var(--color-ink)]">{label}</span>
        <span className="block text-[11px] text-[var(--color-ink-muted)]">{hint}</span>
      </span>
      {busy ? (
        <span className="text-[11px] text-[var(--color-ink-muted)]">…</span>
      ) : (
        <span className="text-[var(--color-ink-muted)]">↓</span>
      )}
    </button>
  );
}

function slug(text: string): string {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "") || "dashboard";
}
