import { useState } from "react";

import {
  Activity,
  ChevronDown,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";

function MetricItem({ label, value }) {
  return (
    <div className="bg-background border
      border-border rounded-lg p-3">

      <p className="text-xs text-muted">
        {label}
      </p>

      <p className="text-xl font-semibold mt-2">
        {value}
      </p>

    </div>
  );
}

export default function ExecutionMetrics({
  metrics,
  terminationReason,
}) {
  const [expanded, setExpanded] = useState(false);

  if (!metrics) return null;

  const groundedness =
    typeof metrics.groundedness_score === "number"
      ? `${Math.round(metrics.groundedness_score * 100)}%`
      : "N/A";

  const agents = Array.isArray(metrics.completed_agents)
    ? metrics.completed_agents
    : [];

  return (
    <div className="border border-border
      rounded-xl bg-surface overflow-hidden">

      {/* Header */}
      <button
        onClick={() => setExpanded((previous) => !previous)}
        aria-expanded={expanded}
        className="w-full flex items-center gap-3
          px-4 py-3 text-left"
      >

        <Activity
          size={17}
          className="text-primary"
        />

        <span className="text-xs font-medium">
          Execution metrics
        </span>

        <span className={`ml-auto text-xs flex
          items-center gap-1.5 ${
            metrics.approved
              ? "text-green-700"
              : "text-amber-600"
          }`}>

          {metrics.approved ? (
            <CheckCircle2 size={14} />
          ) : (
            <AlertCircle size={14} />
          )}

          {metrics.approved
            ? "Verified"
            : "Not verified"}

        </span>

        <ChevronDown
          size={16}
          className={`text-muted transition-transform ${
            expanded ? "rotate-180" : ""
          }`}
        />

      </button>

      {expanded && (
        <div className="border-t border-border p-4">

          {/* Metric cards */}
          <div className="grid grid-cols-2
            sm:grid-cols-3 gap-3">

            <MetricItem
              label="Groundedness"
              value={groundedness}
            />

            <MetricItem
              label="Evidence chunks"
              value={metrics.evidence_count ?? "N/A"}
            />

            <MetricItem
              label="Research queries"
              value={
                Array.isArray(metrics.research_queries)
                  ? metrics.research_queries.length
                  : metrics.research_queries ?? "N/A"
              }
            />

            <MetricItem
              label="Execution steps"
              value={metrics.step_count ?? "N/A"}
            />

            <MetricItem
              label="Revisions"
              value={metrics.revision_count ?? "N/A"}
            />

            <MetricItem
              label="Completed agents"
              value={agents.length}
            />

          </div>

          {/* Groundedness bar */}
          {typeof metrics.groundedness_score === "number" && (
            <div className="mt-5">

              <div className="flex justify-between
                text-xs mb-2">

                <span className="text-muted">
                  Evidence groundedness
                </span>

                <span>{groundedness}</span>

              </div>

              <div className="h-2 rounded-full
                bg-surface-light overflow-hidden">

                <div
                  className="h-full bg-primary rounded-full"
                  style={{
                    width: `${Math.max(
                      0,
                      Math.min(
                        100,
                        metrics.groundedness_score * 100
                      )
                    )}%`,
                  }}
                />

              </div>

            </div>
          )}

          {/* Completed agents */}
          {agents.length > 0 && (
            <div className="mt-5">

              <p className="text-xs text-muted mb-3">
                Completed agents
              </p>

              <div className="flex flex-wrap gap-2">

                {agents.map((agent, index) => (
                  <span
                    key={`${agent}-${index}`}
                    className="px-3 py-1.5 rounded-full
                      bg-primary/10 text-primary
                      text-xs capitalize"
                  >
                    {agent}
                  </span>
                ))}

              </div>

            </div>
          )}

          {/* Termination reason */}
          {terminationReason && (
            <p className="text-xs text-muted mt-5">
              Termination:{" "}
              <span className="capitalize">
                {terminationReason.replaceAll("_", " ")}
              </span>
            </p>
          )}

          <p className="text-xs text-muted mt-3">
            Groundedness measures support from retrieved
            evidence, not independent factual accuracy.
          </p>

        </div>
      )}

    </div>
  );
}