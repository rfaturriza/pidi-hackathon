"use client";

import { useState, useEffect, useCallback } from "react";
import { getISSIList, checkISSI } from "@/lib/api";
import type { ISSIStock } from "@/lib/types";
import { PageHeader, Spinner, EmptyState } from "@/components/ui/shared";
import {
  List,
  Search,
  CheckCircle2,
  XCircle,
  ExternalLink,
} from "lucide-react";
import { clsx } from "clsx";

export default function ISSIPage() {
  const [stocks, setStocks] = useState<ISSIStock[]>([]);
  const [filtered, setFiltered] = useState<ISSIStock[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Single ticker check
  const [checkTicker, setCheckTicker] = useState("");
  const [checkResult, setCheckResult] = useState<{
    ticker: string;
    is_listed: boolean;
    message: string;
  } | null>(null);
  const [checking, setChecking] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const res = await getISSIList();
        setStocks(res.stocks);
        setFiltered(res.stocks);
      } catch (err: any) {
        setError(err.message ?? "Failed to load ISSI list.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  useEffect(() => {
    const q = search.toLowerCase();
    setFiltered(
      stocks.filter(
        (s) =>
          s.ticker.toLowerCase().includes(q) ||
          s.name.toLowerCase().includes(q) ||
          (s.sector && s.sector.toLowerCase().includes(q)),
      ),
    );
  }, [search, stocks]);

  const handleCheck = useCallback(async () => {
    const t = checkTicker.toUpperCase().trim();
    if (!t) return;
    setChecking(true);
    setCheckResult(null);
    try {
      const res = await checkISSI(t);
      setCheckResult({
        ticker: res.ticker,
        is_listed: res.is_in_issi === true,
        message: res.message,
      });
    } catch (err: any) {
      setCheckResult({
        ticker: t,
        is_listed: false,
        message: err.message ?? "Failed to check.",
      });
    } finally {
      setChecking(false);
    }
  }, [checkTicker]);

  return (
    <div className="mx-auto max-w-4xl">
      <PageHeader
        title="OJK ISSI List"
        subtitle="Indonesian Sharia Stock Index — stocks recognized by OJK as Sharia-compliant"
      />

      {/* Quick check */}
      <div className="card mb-6">
        <h3 className="mb-2 text-sm font-semibold text-slate-700">
          Quick ISSI Check
        </h3>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleCheck();
          }}
          className="flex items-center gap-2"
        >
          <input
            value={checkTicker}
            onChange={(e) => setCheckTicker(e.target.value)}
            placeholder="Enter ticker (e.g. BBCA)"
            className="input flex-1"
            disabled={checking}
          />
          <button
            type="submit"
            className="btn-primary"
            disabled={checking || !checkTicker.trim()}
          >
            {checking ? <Spinner className="h-4 w-4" /> : "Check"}
          </button>
        </form>

        {checkResult && (
          <div
            className={clsx(
              "mt-3 flex items-center gap-2 rounded-lg p-3 text-sm",
              checkResult.is_listed
                ? "bg-green-50 text-green-700"
                : "bg-red-50 text-red-700",
            )}
          >
            {checkResult.is_listed ? (
              <CheckCircle2 className="h-5 w-5 shrink-0" />
            ) : (
              <XCircle className="h-5 w-5 shrink-0" />
            )}
            <span>
              <strong>{checkResult.ticker}</strong> — {checkResult.message}
            </span>
          </div>
        )}
      </div>

      {/* Search filter */}
      <div className="relative mb-4">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Filter by ticker, name, or sector…"
          className="input pl-10"
        />
      </div>

      {/* Table */}
      {loading ? (
        <div className="flex items-center justify-center py-20">
          <Spinner className="h-8 w-8" />
        </div>
      ) : error ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={<List className="h-16 w-16" />}
          title="No stocks found"
          description="Try a different search term."
        />
      ) : (
        <div className="overflow-hidden rounded-xl border border-slate-200">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left">
              <tr>
                <th className="px-4 py-3 font-semibold text-slate-600">
                  Ticker
                </th>
                <th className="px-4 py-3 font-semibold text-slate-600">
                  Company Name
                </th>
                <th className="hidden px-4 py-3 font-semibold text-slate-600 sm:table-cell">
                  Sector
                </th>
                <th className="px-4 py-3 text-right font-semibold text-slate-600">
                  Action
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filtered.map((s) => (
                <tr
                  key={s.ticker}
                  className="transition-colors hover:bg-slate-50"
                >
                  <td className="px-4 py-3 font-mono font-semibold text-primary-700">
                    {s.ticker}
                  </td>
                  <td className="px-4 py-3 text-slate-700">{s.name}</td>
                  <td className="hidden px-4 py-3 text-slate-500 sm:table-cell">
                    {s.sector ?? "—"}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <a
                      href={`/screen?ticker=${s.ticker}`}
                      className="inline-flex items-center gap-1 text-xs font-medium text-primary-600 hover:text-primary-800"
                    >
                      Screen
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="border-t border-slate-100 bg-slate-50 px-4 py-2 text-xs text-slate-500">
            Showing {filtered.length} of {stocks.length} stocks
          </div>
        </div>
      )}
    </div>
  );
}
