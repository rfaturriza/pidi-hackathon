"use client";

import { clsx } from "clsx";
import { ratioColor } from "@/lib/utils";
import type { RatioDetail } from "@/lib/types";
import { CheckCircle2, XCircle, AlertCircle } from "lucide-react";

interface Props {
  label: string;
  description: string;
  data: RatioDetail;
}

export function RatioGauge({ label, description, data }: Props) {
  const pct = data.percentage ?? 0;
  const threshold = data.threshold_percentage ?? data.threshold * 100;
  const fill = Math.min(pct / (threshold * 1.5), 1) * 100; // clamp visually

  const StatusIcon =
    data.status === "pass"
      ? CheckCircle2
      : data.status === "fail"
        ? XCircle
        : AlertCircle;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <div className="mb-2 flex items-center justify-between">
        <div>
          <p className="text-sm font-semibold text-slate-700">{label}</p>
          <p className="text-xs text-slate-400">{description}</p>
        </div>
        <StatusIcon className={clsx("h-5 w-5", ratioColor(data.status))} />
      </div>

      {/* Bar */}
      <div className="relative mt-3 h-2 w-full overflow-hidden rounded-full bg-slate-100">
        <div
          className={clsx(
            "absolute left-0 top-0 h-full rounded-full transition-all",
            data.status === "pass"
              ? "bg-green-500"
              : data.status === "fail"
                ? "bg-red-500"
                : "bg-slate-300",
          )}
          style={{ width: `${fill}%` }}
        />
        {/* threshold marker */}
        <div
          className="absolute top-0 h-full w-0.5 bg-slate-400"
          style={{ left: `${(threshold / (threshold * 1.5)) * 100}%` }}
        />
      </div>

      <div className="mt-2 flex items-center justify-between text-xs">
        <span className={clsx("font-semibold", ratioColor(data.status))}>
          {pct != null ? `${pct.toFixed(1)}%` : "N/A"}
        </span>
        <span className="text-slate-400">Threshold: {threshold}%</span>
      </div>
    </div>
  );
}
