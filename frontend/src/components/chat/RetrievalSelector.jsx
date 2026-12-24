import { ChevronDown, Layers3 } from "lucide-react";

const strategies = [
  {
    value: "dense",
    label: "Dense retrieval",
  },
  {
    value: "mmr",
    label: "MMR retrieval",
  },
  {
    value: "bm25",
    label: "BM25 retrieval",
  },
  {
    value: "hybrid",
    label: "Hybrid retrieval",
  },
  {
    value: "reranked",
    label: "Reranked retrieval",
  },
];

const enableReranker =
  import.meta.env.VITE_ENABLE_RERANKER !== "false";

const availableStrategies = strategies.filter(
  (strategy) =>
    strategy.value !== "reranked" || enableReranker
);

export default function RetrievalSelector({
  value,
  onChange,
  disabled,
}) {
  return (
    <div className="relative flex items-center gap-2 text-muted">
      <Layers3 size={15} />

      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        disabled={disabled}
        aria-label="Retrieval strategy"
        className="appearance-none bg-transparent
          text-xs outline-none cursor-pointer
          pr-5 py-2 disabled:opacity-50"
      >
        {availableStrategies.map((strategy) => (
          <option
            key={strategy.value}
            value={strategy.value}
          >
            {strategy.label}
          </option>
        ))}
      </select>

      <ChevronDown
        size={13}
        className="absolute right-0 pointer-events-none"
      />
    </div>
  );
}