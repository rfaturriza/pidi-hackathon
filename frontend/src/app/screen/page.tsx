"use client";

import { Suspense, useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { screenStock } from "@/lib/api";
import type { ScreeningResponse } from "@/lib/types";
import { TickerSearch } from "@/components/screening/ticker-search";
import { ScreeningResultView } from "@/components/screening/screening-result";
import { PageHeader, Spinner, EmptyState } from "@/components/ui/shared";
import { Search } from "lucide-react";

export default function ScreenPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center py-20">
          <Spinner className="h-8 w-8" />
        </div>
      }
    >
      <ScreenContent />
    </Suspense>
  );
}

function ScreenContent() {
  const searchParams = useSearchParams();
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScreeningResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Auto-screen if ticker is in URL query
  useEffect(() => {
    const ticker = searchParams.get("ticker");
    if (ticker) handleScreen(ticker);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams]);

  async function handleScreen(ticker: string) {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await screenStock(ticker);
      setResult(res);
    } catch (err: any) {
      setError(err.message ?? "Failed to screen stock. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader
        title="Sharia Stock Screener"
        subtitle="Analyze individual stocks against AAOIFI Sharia compliance standards"
      />

      <TickerSearch onSelect={handleScreen} loading={loading} />

      <div className="mt-8">
        {loading && (
          <div className="flex flex-col items-center py-20">
            <Spinner className="h-8 w-8" />
            <p className="mt-4 text-sm text-slate-500">
              Fetching financial data & running compliance checks…
            </p>
          </div>
        )}

        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {result && !loading && result.success && result.data && (
          <ScreeningResultView data={result.data} />
        )}

        {result && !result.success && (
          <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {result.error ?? "Unknown error occurred."}
          </div>
        )}

        {!loading && !result && !error && (
          <EmptyState
            icon={<Search className="h-16 w-16" />}
            title="Enter a stock ticker"
            description="Type an IDX stock ticker like TLKM, BBCA, or ASII to begin the Sharia compliance screening."
          />
        )}
      </div>
    </div>
  );
}
