"use client";

import { useState } from "react";
import { screenPortfolio } from "@/lib/api";
import type { PortfolioResponse, ScreeningResult } from "@/lib/types";
import { ComplianceBadge } from "@/components/ui/compliance-badge";
import { PageHeader, Spinner, EmptyState } from "@/components/ui/shared";
import { ScreeningResultView } from "@/components/screening/screening-result";
import { Briefcase, Plus, X, ArrowRight, PieChart } from "lucide-react";
import { clsx } from "clsx";

export default function PortfolioPage() {
  const [tickers, setTickers] = useState<string[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<PortfolioResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [expandedTicker, setExpandedTicker] = useState<string | null>(null);

  function addTicker() {
    const t = input.toUpperCase().trim();
    if (t && !tickers.includes(t)) {
      setTickers([...tickers, t]);
    }
    setInput("");
  }

  function removeTicker(t: string) {
    setTickers(tickers.filter((x) => x !== t));
  }

  async function handleScreen() {
    if (tickers.length === 0) return;
    setLoading(true);
    setError(null);
    setResult(null);
    setExpandedTicker(null);
    try {
      const res = await screenPortfolio(tickers);
      setResult(res);
    } catch (err: any) {
      setError(err.message ?? "Failed to screen portfolio.");
    } finally {
      setLoading(false);
    }
  }

  const summary = result?.summary;

  return (
    <div className="mx-auto max-w-4xl">
      <PageHeader
        title="Portfolio Screener"
        subtitle="Screen multiple stocks at once and see an overall compliance summary"
      />

      {/* Ticker input */}
      <div className="card">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            addTicker();
          }}
          className="flex items-center gap-2"
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Add ticker (e.g. TLKM)"
            className="input flex-1"
            disabled={loading}
          />
          <button
            type="submit"
            className="btn-secondary"
            disabled={loading || !input.trim()}
          >
            <Plus className="h-4 w-4" /> Add
          </button>
        </form>

        {tickers.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2">
            {tickers.map((t) => (
              <span
                key={t}
                className="flex items-center gap-1 rounded-full bg-primary-50 px-3 py-1 text-sm font-medium text-primary-700"
              >
                {t}
                <button
                  onClick={() => removeTicker(t)}
                  className="ml-1 rounded-full p-0.5 hover:bg-primary-100"
                >
                  <X className="h-3 w-3" />
                </button>
              </span>
            ))}
          </div>
        )}

        <button
          onClick={handleScreen}
          disabled={loading || tickers.length === 0}
          className="btn-primary mt-4"
        >
          Screen Portfolio ({tickers.length})
          <ArrowRight className="h-4 w-4" />
        </button>
      </div>

      <div className="mt-8">
        {loading && (
          <div className="flex flex-col items-center py-20">
            <Spinner className="h-8 w-8" />
            <p className="mt-4 text-sm text-slate-500">
              Screening {tickers.length} stocks…
            </p>
          </div>
        )}

        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Summary */}
        {summary && !loading && (
          <div className="animate-fade-in-up space-y-6">
            <div className="card">
              <div className="mb-3 flex items-center gap-2">
                <PieChart className="h-5 w-5 text-primary-600" />
                <h3 className="font-semibold text-slate-800">
                  Portfolio Summary
                </h3>
              </div>
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
                <StatBox
                  label="Total"
                  value={summary.successfully_screened}
                  color="text-slate-700"
                />
                <StatBox
                  label="Compliant"
                  value={summary.breakdown.compliant}
                  color="text-green-600"
                />
                <StatBox
                  label="Non-Compliant"
                  value={summary.breakdown.non_compliant}
                  color="text-red-600"
                />
                <StatBox
                  label="Doubtful / Other"
                  value={
                    summary.breakdown.doubtful +
                    summary.breakdown.insufficient_data
                  }
                  color="text-amber-600"
                />
              </div>

              {/* Compliance bar */}
              <div className="mt-4">
                <div className="mb-1 flex items-center justify-between text-xs text-slate-500">
                  <span>Compliance Rate</span>
                  <span className="font-semibold">
                    {summary.compliance_rate.toFixed(0)}%
                  </span>
                </div>
                <div className="h-3 w-full overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-green-400 to-primary-500 transition-all"
                    style={{ width: `${summary.compliance_rate}%` }}
                  />
                </div>
              </div>
            </div>

            {/* Individual results list */}
            <div className="space-y-3">
              {result?.results.map((r) => (
                <div
                  key={r.ticker}
                  className="card cursor-pointer"
                  onClick={() =>
                    setExpandedTicker(
                      expandedTicker === r.ticker ? null : r.ticker,
                    )
                  }
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="font-mono font-semibold text-slate-800">
                        {r.ticker}
                      </span>
                      <span className="ml-2 text-sm text-slate-500">
                        {r.company_name}
                      </span>
                    </div>
                    <ComplianceBadge decision={r.compliance_decision} />
                  </div>
                  <p className="mt-1 text-xs text-slate-400">{r.summary}</p>

                  {expandedTicker === r.ticker && (
                    <div className="mt-4 border-t border-slate-100 pt-4">
                      <ScreeningResultView data={r} />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {!loading && !result && !error && (
          <EmptyState
            icon={<Briefcase className="h-16 w-16" />}
            title="Add stocks to your portfolio"
            description="Enter multiple stock tickers above, then screen them all at once to see a compliance summary."
          />
        )}
      </div>
    </div>
  );
}

function StatBox({
  label,
  value,
  color,
}: {
  label: string;
  value: number;
  color: string;
}) {
  return (
    <div className="rounded-lg bg-slate-50 p-3 text-center">
      <p className={clsx("text-2xl font-bold", color)}>{value}</p>
      <p className="text-xs text-slate-500">{label}</p>
    </div>
  );
}
