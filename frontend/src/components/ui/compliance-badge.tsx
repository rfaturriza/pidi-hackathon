"use client";

import { decisionBadge } from "@/lib/utils";
import type { ComplianceDecision } from "@/lib/types";

export function ComplianceBadge({
  decision,
}: {
  decision: ComplianceDecision;
}) {
  const { label, className, emoji } = decisionBadge(decision);
  return (
    <span className={className}>
      {emoji} {label}
    </span>
  );
}
