import {
  CheckCircle2,
  Loader2,
  BrainCircuit,
} from "lucide-react";

const agentLabels = {
  supervisor: "Supervisor",
  research: "Research agent",
  analysis: "Analysis agent",
  verification: "Verification agent",
  finalizer: "Finalizing answer",
};

export default function AgentProgress({ progress = [] }) {
  return (
    <div className="border border-border rounded-xl
      bg-surface p-4 space-y-4">

      <div className="flex items-center gap-2
        text-sm font-medium text-primary">

        <BrainCircuit size={19} />
        Multi-agent execution

      </div>

      {progress.map((step, index) => (
        <div
          key={index}
          className="flex items-center gap-3 text-xs"
        >
          <CheckCircle2
            size={16}
            className="text-green-700"
          />

          <span>
            {agentLabels[step.agent] || step.agent}
          </span>

          <span className="ml-auto text-muted capitalize">
            {step.status}
          </span>
        </div>
      ))}

      <div className="flex items-center gap-3
        text-xs text-muted">

        <Loader2
          size={16}
          className="animate-spin text-primary"
        />

        Waiting for next agent update...

      </div>

    </div>
  );
}