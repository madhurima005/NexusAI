import { useEffect, useRef, useState } from "react";
import { useSelector, useDispatch } from "react-redux";

import {
  Loader2,
  AlertCircle,
  Copy,
  Check,
  RefreshCw,
  ArrowDown,
} from "lucide-react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { toast } from "sonner";

import Logo from "../ui/Logo";
import ChatComposer from "./ChatComposer";
import AgentProgress from "./AgentProgress";
import ExecutionMetrics from "./ExecutionMetrics";

import {
  fetchMessages,
} from "../../features/conversation/conversationSlice";

// =========================
// COPY RESPONSE BUTTON
// =========================

function CopyResponse({ content }) {
  const [copied, setCopied] = useState(false);
  const timeoutRef = useRef(null);

  useEffect(() => {
    return () => clearTimeout(timeoutRef.current);
  }, []);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content);

      setCopied(true);

      clearTimeout(timeoutRef.current);

      timeoutRef.current = setTimeout(() => {
        setCopied(false);
      }, 2000);

    } catch {
      toast.error("Unable to copy response.");
    }
  };

  return (
    <button
      type="button"
      onClick={handleCopy}
      title={copied ? "Copied" : "Copy response"}
      aria-label={copied ? "Copied" : "Copy response"}
      className="flex items-center gap-2
        text-xs text-muted hover:text-primary
        hover:bg-surface px-3 py-2
        rounded-lg transition-colors"
    >
      {copied ? (
        <Check size={15} className="text-primary" />
      ) : (
        <Copy size={15} />
      )}

      {copied ? "Copied" : "Copy response"}
    </button>
  );
}

// =========================
// CHAT PANEL
// =========================

export default function ChatPanel() {
  const dispatch = useDispatch();

  const bottomRef = useRef(null);
  const scrollRef = useRef(null);
  const shouldAutoScroll = useRef(true);

  const [showScrollButton, setShowScrollButton] =
    useState(false);

  const {
    workspaceId,
    activeConversationId,
    messages,
    loadingMessages,
    messageError,
    sending,
    sendError,
    agentProgress,
    metrics,
    terminationReason,
  } = useSelector((state) => state.conversation);

  // =========================
  // SCROLL MANAGEMENT
  // =========================

  const scrollToBottom = (behavior = "smooth") => {
    bottomRef.current?.scrollIntoView({
      behavior,
      block: "end",
    });
  };

  const handleScroll = () => {
    const container = scrollRef.current;

    if (!container) return;

    const distanceFromBottom =
      container.scrollHeight -
      container.scrollTop -
      container.clientHeight;

    const nearBottom = distanceFromBottom < 120;

    shouldAutoScroll.current = nearBottom;

    setShowScrollButton(!nearBottom);
  };

  useEffect(() => {
    shouldAutoScroll.current = true;
    setShowScrollButton(false);
  }, [activeConversationId]);

  useEffect(() => {
    if (shouldAutoScroll.current) {
      scrollToBottom(sending ? "auto" : "smooth");
    }
  }, [
    messages,
    sending,
    agentProgress,
    metrics,
    loadingMessages,
    activeConversationId,
  ]);

  // =========================
  // RETRY MESSAGE HISTORY
  // =========================

  const retryHistory = () => {
    if (!workspaceId || !activeConversationId) return;

    dispatch(
      fetchMessages({
        workspaceId,
        conversationId: activeConversationId,
      })
    );
  };

  return (
    <section className="flex-1 min-w-0 min-h-0
      flex flex-col bg-white relative">

      {/* Scrollable conversation */}

      <div
        ref={scrollRef}
        onScroll={handleScroll}
        className="flex-1 min-h-0 overflow-y-auto
          px-4 sm:px-6 lg:px-8 py-6 sm:py-8"
      >
        <div className="max-w-3xl mx-auto space-y-8">

          {/* Loading state */}

          {loadingMessages ? (
            <div className="flex flex-col items-center
              justify-center gap-3 py-24">

              <Loader2
                size={25}
                className="animate-spin text-primary"
              />

              <p className="text-sm text-muted">
                Loading conversation...
              </p>

            </div>

          ) : messageError ? (

            /* Error state */

            <div className="flex flex-col items-center
              text-center gap-4 py-20">

              <div className="w-12 h-12 rounded-xl
                bg-red-50 flex items-center
                justify-center">

                <AlertCircle
                  size={24}
                  className="text-red-500"
                />

              </div>

              <p className="text-sm text-red-600">
                {messageError}
              </p>

              <button
                onClick={retryHistory}
                className="flex items-center gap-2
                  px-4 py-2 border border-border
                  rounded-lg text-sm
                  hover:bg-surface transition-colors"
              >
                <RefreshCw size={15} />
                Try again
              </button>

            </div>

          ) : messages.length === 0 ? (

            /* Welcome screen */

            <div className="flex flex-col items-center
              justify-center text-center
              py-16 sm:py-24">

              <div className="w-20 h-20 rounded-2xl
                bg-primary flex items-center
                justify-center mb-7 shadow-sm">

                <Logo
                  compact
                  size="xl"
                  variant="dark"
                />

              </div>

              <span className="font-mono text-[10px]
                tracking-[0.2em] uppercase
                text-primary mb-4">

                Research Intelligence

              </span>

              <h1 className="font-editorial
                text-3xl sm:text-5xl
                text-ink mb-4">

                What would you like to explore?

              </h1>

              <p className="text-sm text-muted
                max-w-md leading-relaxed">

                Ask questions, analyze documents and
                discover evidence-backed insights with
                your AI research workspace.

              </p>

              {!activeConversationId && (
                <p className="text-xs text-muted mt-5">
                  Create a conversation to get started.
                </p>
              )}

            </div>

          ) : (

            /* Conversation messages */

            messages.map((message, index) => {
              const isUser =
                message.role === "human" ||
                message.role === "user";

              return (
                <div
                  key={`${activeConversationId}-${index}`}
                  className={`flex ${
                    isUser
                      ? "justify-end"
                      : "justify-start"
                  }`}
                >

                  {isUser ? (

                    /* User message */

                    <div className="max-w-[92%]
                      sm:max-w-[85%]
                      bg-surface border border-border
                      rounded-2xl rounded-br-md
                      px-4 sm:px-5 py-3 sm:py-4
                      text-sm leading-relaxed
                      text-ink whitespace-pre-wrap
                      break-words">

                      {message.content}

                    </div>

                  ) : (

                    /* AI response */

                    <article className="w-full min-w-0">

                      <div className="flex items-center
                        gap-3 mb-5">

                        <div className="w-9 h-9
                          rounded-lg bg-primary
                          flex items-center
                          justify-center shrink-0">

                          <Logo
                            compact
                            size="sm"
                            variant="dark"
                          />

                        </div>

                        <div>
                          <p className="text-sm
                            font-semibold text-ink">

                            NexusAI

                          </p>

                          <p className="text-[10px]
                            text-muted font-mono
                            uppercase tracking-wider">

                            Research Assistant

                          </p>
                        </div>

                      </div>

                      {/* Formatted Markdown response */}

                      <div className="ai-response">

                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                        >
                          {message.content}
                        </ReactMarkdown>

                      </div>

                      {/* Response actions */}

                      <div className="flex items-center
                        gap-2 mt-5 pt-3
                        border-t border-border/60">

                        <CopyResponse
                          content={message.content}
                        />

                      </div>

                    </article>
                  )}

                </div>
              );
            })
          )}

          {/* Live agent execution */}

          {sending && (
            <div
              role="status"
              className="space-y-3"
            >
              <AgentProgress
                progress={agentProgress ?? []}
              />
            </div>
          )}

          {/* Execution metrics */}

          {!sending &&
            !loadingMessages &&
            !messageError &&
            metrics && (

              <ExecutionMetrics
                metrics={metrics}
                terminationReason={terminationReason}
              />

            )}

          {/* Execution error */}

          {sendError && (
            <div
              role="alert"
              className="flex items-start gap-3
                text-sm text-red-600
                bg-red-50 border border-red-100
                rounded-xl p-4"
            >

              <AlertCircle
                size={18}
                className="shrink-0 mt-0.5"
              />

              <div>
                <p className="font-medium mb-1">
                  Unable to complete request
                </p>

                <p className="text-xs leading-relaxed">
                  {sendError}
                </p>
              </div>

            </div>
          )}

          <div ref={bottomRef} />

        </div>
      </div>

      {/* Scroll to latest message */}

      {showScrollButton && (
        <div className="flex justify-center py-2">

          <button
            type="button"
            aria-label="Scroll to latest message"
            onClick={() => {
              shouldAutoScroll.current = true;
              scrollToBottom();
              setShowScrollButton(false);
            }}
            className="w-9 h-9 rounded-full
              bg-white border border-border
              shadow-sm flex items-center
              justify-center text-muted
              hover:text-primary
              hover:bg-surface transition-colors"
          >
            <ArrowDown size={17} />
          </button>

        </div>
      )}

      {/* Chat composer */}

      <ChatComposer key={activeConversationId} />

    </section>
  );
}