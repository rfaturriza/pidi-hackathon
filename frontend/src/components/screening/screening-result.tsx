"use client";

import ReactMarkdown from "react-markdown";
import type { ScreeningResult } from "@/lib/types";
import { ComplianceBadge } from "@/components/ui/compliance-badge";
import { RatioGauge } from "@/components/screening/ratio-gauge";
import { formatCompact } from "@/lib/utils";
import {
  Building2,
  Scale,
  Droplets,
  FileCheck2,
  Lightbulb,
  Shield,
  Sparkles,
  Gauge,
} from "lucide-react";

export function ScreeningResultView({ data }: { data: ScreeningResult }) {
  const meta = data.metadata as Record<string, any>;

  return (
    <div className="animate-fade-in-up space-y-6">
      {/* Header card */}
      <div className="card flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="mb-1 flex items-center gap-3">
            <h2 className="text-xl font-bold text-slate-900">{data.ticker}</h2>
            <ComplianceBadge decision={data.compliance_decision} />
          </div>
          <p className="text-sm text-slate-500">{data.company_name}</p>
          {meta?.sector && (
            <p className="mt-1 text-xs text-slate-400">
              {meta.sector} · {meta.industry}
            </p>
          )}
        </div>
        <div className="text-right">
          {data.confidence != null && (
            <div className="mb-1 flex items-center justify-end gap-1.5">
              <Gauge className="h-4 w-4 text-primary-600" />
              <span className="text-sm text-slate-500">Confidence:</span>
              <span className="font-semibold text-primary-700">
                {(data.confidence * 100).toFixed(0)}%
              </span>
            </div>
          )}
          {meta?.market_cap && (
            <p className="text-sm text-slate-500">
              Market Cap:{" "}
              <span className="font-semibold text-slate-700">
                {formatCompact(meta.market_cap as number)}
              </span>
            </p>
          )}
          <p className="text-xs text-slate-400">
            Screened: {new Date(data.screening_date).toLocaleDateString()}
          </p>
        </div>
      </div>

      {/* Summary */}
      <div className="card">
        <p className="text-sm leading-relaxed text-slate-700">{data.summary}</p>
      </div>

      {/* Business Activity */}
      <div className="card">
        <div className="mb-3 flex items-center gap-2">
          <Building2 className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-slate-800">Business Activity</h3>
        </div>
        <p className="text-sm text-slate-600">
          {data.business_activity.summary}
        </p>
        <p className="mt-2 text-xs text-slate-400">
          Sector check: {data.business_activity.sector_check?.reason}
        </p>
      </div>

      {/* Financial Ratios */}
      <div>
        <div className="mb-3 flex items-center gap-2">
          <Scale className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-slate-800">
            AAOIFI Financial Ratios
          </h3>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <RatioGauge
            label="Debt Ratio"
            description="Interest-Bearing Debt / Total Assets < 33%"
            data={data.financial_ratios.ratios.debt_ratio}
          />
          <RatioGauge
            label="Liquid Assets"
            description="(Cash + Receivables) / Total Assets < 67%"
            data={data.financial_ratios.ratios.liquid_assets_ratio}
          />
          <RatioGauge
            label="Receivables"
            description="Receivables / Total Assets < 49%"
            data={data.financial_ratios.ratios.receivables_ratio}
          />
          <RatioGauge
            label="Interest Income"
            description="Interest Income / Total Revenue < 5%"
            data={data.financial_ratios.ratios.interest_income_ratio}
          />
        </div>
      </div>

      {/* Purification */}
      <div className="card">
        <div className="mb-3 flex items-center gap-2">
          <Droplets className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-slate-800">Income Purification</h3>
        </div>
        {data.income_purification.requires_purification ? (
          <>
            <p className="text-sm text-slate-600">
              {data.income_purification.message}
            </p>
            <div className="mt-3 flex items-center gap-4 rounded-lg bg-amber-50 p-3 text-sm">
              <span className="text-2xl font-bold text-amber-600">
                {data.income_purification.percentage?.toFixed(2)}%
              </span>
              <p className="text-amber-700">
                of dividends should be donated to charity
              </p>
            </div>
          </>
        ) : (
          <p className="text-sm text-green-600">
            No income purification required ✓
          </p>
        )}
      </div>

      {/* OJK ISSI / JII */}
      <div className="card">
        <div className="mb-3 flex items-center gap-2">
          <FileCheck2 className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-slate-800">
            OJK Sharia Index Validation
          </h3>
        </div>
        <div className="flex items-center gap-2">
          <Shield
            className={`h-5 w-5 ${
              data.ojk_issi_validation.is_listed === true
                ? "text-green-500"
                : data.ojk_issi_validation.is_listed === false
                  ? "text-red-500"
                  : "text-slate-400"
            }`}
          />
          <p className="text-sm text-slate-600">
            {data.ojk_issi_validation.message}
          </p>
        </div>
        {data.ojk_issi_validation.indices &&
          data.ojk_issi_validation.indices.length > 0 && (
            <div className="mt-2 flex gap-2">
              {data.ojk_issi_validation.indices.map((idx) => (
                <span
                  key={idx}
                  className="rounded-full bg-green-50 px-2.5 py-0.5 text-xs font-medium text-green-700"
                >
                  {idx}
                </span>
              ))}
            </div>
          )}
      </div>

      {/* Recommendations */}
      {data.recommendations.length > 0 && (
        <div className="card">
          <div className="mb-3 flex items-center gap-2">
            <Lightbulb className="h-5 w-5 text-gold-500" />
            <h3 className="font-semibold text-slate-800">Recommendations</h3>
          </div>
          <ul className="space-y-2">
            {data.recommendations.map((rec, i) => (
              <li
                key={i}
                className="flex items-start gap-2 text-sm text-slate-600"
              >
                <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-primary-50 text-xs font-semibold text-primary-700">
                  {i + 1}
                </span>
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* AI Explanation */}
      {data.ai_explanation && (
        <div className="card">
          <div className="mb-3 flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-purple-500" />
            <h3 className="font-semibold text-slate-800">AI Explanation</h3>
          </div>
          <div className="prose prose-sm prose-slate max-w-none">
            <ReactMarkdown>{data.ai_explanation}</ReactMarkdown>
          </div>
        </div>
      )}

      {/* Disclaimer */}
      <p className="text-center text-xs text-slate-400">
        This screening is based on AAOIFI standards and publicly available data.
        Consult a qualified Islamic scholar before making investment decisions.
      </p>
    </div>
  );
}
