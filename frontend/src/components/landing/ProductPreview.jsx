import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  Orbit, FileText, CheckCircle2,
  Circle, Loader2, Play, RotateCcw,
  Network, Search, Brain, ShieldCheck
} from "lucide-react";

const agents = [
  { name: "Supervisor", icon: Network, task: "Planning research strategy" },
  { name: "Research", icon: Search, task: "Retrieving relevant evidence" },
  { name: "Analysis", icon: Brain, task: "Analyzing document findings" },
  { name: "Verification", icon: ShieldCheck, task: "Checking claims and citations" },
];

const documents = [
  "System Design.pdf",
  "Database Notes.pdf",
];

const examples = [
  {
    question: "What is CAP theorem?",
    answer: "During a network partition, a distributed system must trade off consistency against availability.",
    source: "System Design.pdf · Page 4",
  },
  {
    question: "What are the benefits of load balancing?",
    answer: "Load balancing distributes incoming traffic across servers, improving scalability, availability and fault tolerance.",
    source: "System Design.pdf · Page 8",
  },
];

export default function ProductPreview() {
  const [selected, setSelected] = useState(0);
  const [step, setStep] = useState(0);
  const [running, setRunning] = useState(false);

  const example = examples[selected];
  const completed = step === agents.length;

  useEffect(() => {
    if (!running) return;

    if (step === agents.length) {
      setRunning(false);
      return;
    }

    const timer = setTimeout(() => {
      setStep((previous) => previous + 1);
    }, 1100);

    return () => clearTimeout(timer);
  }, [running, step]);

  function runDemo() {
    setStep(0);
    setRunning(true);
  }

  function changeQuestion(index) {
    setRunning(false);
    setStep(0);
    setSelected(index);
  }

  return (
    <section className="relative max-w-6xl mx-auto px-6 pb-28">

      <div className="text-center mb-12">
        <p className="text-primary-light text-xs font-semibold tracking-widest uppercase">
          Experience NexusAI
        </p>

        <h2 className="mt-4 text-4xl md:text-5xl font-bold tracking-tight">
          See intelligence in action.
        </h2>

        <p className="text-muted mt-4">
          From raw documents to evidence-backed insights.
        </p>
      </div>

      <motion.div
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
        className="border border-border rounded-2xl overflow-hidden bg-surface shadow-2xl shadow-violet-500/10"
      >

        {/* Browser header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-border">

          <div className="flex gap-2">
            <span className="w-3 h-3 rounded-full bg-red-500" />
            <span className="w-3 h-3 rounded-full bg-yellow-500" />
            <span className="w-3 h-3 rounded-full bg-green-500" />
          </div>

          <span className="text-xs text-muted">
            NexusAI / Research workspace
          </span>

          <span className="text-xs text-primary-light bg-primary/10 px-3 py-1 rounded-full">
            Demo
          </span>
        </div>

        <div className="grid md:grid-cols-[240px_1fr]">

          {/* Knowledge base */}
          <aside className="bg-background/50 border-b md:border-b-0 md:border-r border-border p-5">

            <div className="flex items-center gap-2 mb-8">
              <Orbit className="text-primary-light" />
              <span className="font-bold">NexusAI</span>
            </div>

            <p className="text-xs text-muted tracking-wider mb-4">
              KNOWLEDGE BASE
            </p>

            <div className="space-y-3">
              {documents.map((document) => (
                <div
                  key={document}
                  className="bg-surface-light border border-border rounded-lg p-3"
                >
                  <div className="flex items-center gap-2">
                    <FileText
                      size={16}
                      className="text-primary-light shrink-0"
                    />

                    <span className="text-xs break-all">
                      {document}
                    </span>
                  </div>

                  <p className="text-xs text-emerald-400 mt-2">
                    ● Indexed
                  </p>
                </div>
              ))}
            </div>

            <p className="mt-6 text-xs text-muted">
              2 sample documents
            </p>
          </aside>

          {/* Research panel */}
          <div className="p-5 md:p-8">

            <p className="text-xs text-muted tracking-wider mb-4">
              RESEARCH CONVERSATION
            </p>

            <div className="flex flex-wrap gap-2 mb-6">
              {examples.map((item, index) => (
                <button
                  key={item.question}
                  onClick={() => changeQuestion(index)}
                  className={`text-xs px-3 py-2 rounded-lg border transition ${
                    selected === index
                      ? "border-primary/50 bg-primary/10 text-primary-light"
                      : "border-border text-muted hover:text-white"
                  }`}
                >
                  {item.question}
                </button>
              ))}
            </div>

            <div className="flex justify-end mb-6">
              <div className="bg-surface-light rounded-xl px-5 py-3 text-sm">
                {example.question}
              </div>
            </div>

            {/* Agent execution */}
            <div className="border border-border rounded-xl p-5">

              <div className="flex items-center justify-between mb-5">
                <h3 className="font-medium">
                  Agent execution
                </h3>

                <span className="text-xs text-muted">
                  {step}/{agents.length} completed
                </span>
              </div>

              <div className="space-y-5">
                {agents.map((agent, index) => {
                  const Icon = agent.icon;
                  const done = index < step;
                  const active = running && index === step;

                  return (
                    <div
                      key={agent.name}
                      className="flex items-center gap-3"
                    >
                      <div className="p-2 rounded-lg bg-primary/10">
                        <Icon size={18} className="text-primary-light" />
                      </div>

                      <div className="flex-1">
                        <p className="text-sm font-medium">
                          {agent.name}
                        </p>

                        <p className="text-xs text-muted">
                          {agent.task}
                        </p>
                      </div>

                      {done ? (
                        <CheckCircle2
                          size={19}
                          className="text-emerald-400"
                        />
                      ) : active ? (
                        <Loader2
                          size={19}
                          className="animate-spin text-primary-light"
                        />
                      ) : (
                        <Circle size={19} className="text-muted" />
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Progress bar */}
              <div className="h-1.5 bg-surface-light rounded-full mt-6 overflow-hidden">
                <motion.div
                  animate={{
                    width: `${step / agents.length * 100}%`
                  }}
                  className="h-full bg-primary rounded-full"
                />
              </div>
            </div>

            {/* Final answer */}
            {completed && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="mt-6 border border-border rounded-xl p-5"
              >
                <div className="flex items-center gap-2 text-emerald-400 text-xs mb-3">
                  <ShieldCheck size={16} />
                  Simulated verification complete
                </div>

                <h3 className="font-semibold mb-3">
                  Research findings
                </h3>

                <p className="text-sm text-muted leading-relaxed">
                  {example.answer}
                </p>

                <span className="inline-block mt-4 text-xs text-primary-light bg-primary/10 px-3 py-2 rounded-md">
                  {example.source}
                </span>
              </motion.div>
            )}

            <button
              onClick={runDemo}
              disabled={running}
              className="mt-6 flex items-center justify-center gap-2 w-full bg-primary hover:bg-violet-500 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg py-3 text-sm font-medium transition"
            >
              {running ? (
                <Loader2 size={16} className="animate-spin" />
              ) : completed ? (
                <RotateCcw size={16} />
              ) : (
                <Play size={16} />
              )}

              {running
                ? "Agents are working..."
                : completed
                ? "Run demo again"
                : "Run interactive demo"}
            </button>

            <p className="text-center text-xs text-muted mt-3">
              Simulated workflow · No API calls
            </p>

          </div>
        </div>
      </motion.div>
    </section>
  );
}