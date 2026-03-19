"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import { Search, ArrowRight } from "lucide-react";
import { searchStocks } from "@/lib/api";
import type { SearchResult } from "@/lib/types";

interface Props {
  onSelect: (ticker: string) => void;
  loading?: boolean;
}

export function TickerSearch({ onSelect, loading }: Props) {
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState<SearchResult[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const debounceRef = useRef<NodeJS.Timeout>();
  const wrapperRef = useRef<HTMLDivElement>(null);

  // Close on outside click
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (
        wrapperRef.current &&
        !wrapperRef.current.contains(e.target as Node)
      ) {
        setShowSuggestions(false);
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  const handleChange = useCallback((value: string) => {
    setQuery(value);
    clearTimeout(debounceRef.current);

    if (value.length < 2) {
      setSuggestions([]);
      setShowSuggestions(false);
      return;
    }

    debounceRef.current = setTimeout(async () => {
      try {
        const res = await searchStocks(value);
        setSuggestions(res.results);
        setShowSuggestions(res.results.length > 0);
      } catch {
        setSuggestions([]);
      }
    }, 300);
  }, []);

  const submit = useCallback(
    (ticker?: string) => {
      const t = (ticker ?? query).toUpperCase().trim();
      if (!t) return;
      setShowSuggestions(false);
      onSelect(t);
    },
    [query, onSelect],
  );

  return (
    <div ref={wrapperRef} className="relative w-full max-w-lg">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          submit();
        }}
        className="flex items-center gap-2"
      >
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            value={query}
            onChange={(e) => handleChange(e.target.value)}
            onFocus={() => suggestions.length > 0 && setShowSuggestions(true)}
            placeholder="Enter ticker (e.g. TLKM) or company name"
            className="input pl-10"
            disabled={loading}
          />
        </div>
        <button
          type="submit"
          className="btn-primary"
          disabled={loading || !query.trim()}
        >
          Screen
          <ArrowRight className="h-4 w-4" />
        </button>
      </form>

      {/* Autocomplete */}
      {showSuggestions && (
        <ul className="absolute left-0 top-full z-50 mt-1 w-full overflow-hidden rounded-xl border border-slate-200 bg-white shadow-lg">
          {suggestions.map((s) => (
            <li key={s.ticker}>
              <button
                type="button"
                onClick={() => {
                  setQuery(s.ticker);
                  submit(s.ticker);
                }}
                className="flex w-full items-center gap-3 px-4 py-3 text-left text-sm transition-colors hover:bg-slate-50"
              >
                <span className="font-mono font-semibold text-primary-700">
                  {s.ticker}
                </span>
                <span className="text-slate-500">{s.name}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
