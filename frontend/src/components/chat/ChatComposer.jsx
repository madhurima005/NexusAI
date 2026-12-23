import { useState } from "react";
import { ArrowUp, Loader2 } from "lucide-react";
import { useSelector } from "react-redux";
import { toast } from "sonner";

import useAgentStream from "../../hooks/useAgentStream";
import RetrievalSelector from "./RetrievalSelector";

export default function ChatComposer() {
  const { send } = useAgentStream();

  const [message, setMessage] = useState("");
  const [strategy, setStrategy] = useState("dense");

  const {
    workspaceId,
    activeConversationId,
    sending,
    creating,
    loadingMessages,
    messageError,
  } = useSelector((state) => state.conversation);

  const disabled =
    !workspaceId ||
    !activeConversationId ||
    sending ||
    creating ||
    loadingMessages ||
    Boolean(messageError);

  const handleSend = async () => {
    const text = message.trim();

    if (!text || disabled) return;

    setMessage("");

    try {
      await send({
        workspaceId,
        conversationId: activeConversationId,
        message: text,
        strategy,
      });

    } catch (error) {
      if (error.name !== "AbortError") {
        setMessage(text);

        toast.error(
          error.message || "Unable to generate an answer."
        );
      }
    }
  };

  const handleKeyDown = (event) => {
    if (event.nativeEvent.isComposing) return;

    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="px-6 pb-4 pt-3">

      <div className="max-w-3xl mx-auto
        border border-border rounded-2xl
        bg-surface p-4">

        {/* Message input */}
        <textarea
          value={message}
          onChange={(event) =>
            setMessage(event.target.value)
          }
          onKeyDown={handleKeyDown}
          disabled={disabled}
          maxLength={10000}
          rows={2}
          placeholder={
            sending
              ? "Generating your answer..."
              : activeConversationId
              ? "Ask your documents..."
              : "Create a conversation to get started."
          }
          className="w-full bg-transparent
            resize-none outline-none text-sm
            disabled:opacity-60"
        />

        {/* Composer controls */}
        <div className="flex items-center
          justify-between mt-3">

          {/* Retrieval strategy */}
          <RetrievalSelector
            value={strategy}
            onChange={setStrategy}
            disabled={disabled}
          />

          {/* Send button */}
          <button
            onClick={handleSend}
            disabled={disabled || !message.trim()}
            aria-label="Send message"
            className="bg-primary text-white
              rounded-lg p-2.5
              hover:bg-primary-light
              disabled:opacity-40
              transition-colors"
          >
            {sending ? (
              <Loader2
                size={18}
                className="animate-spin"
              />
            ) : (
              <ArrowUp size={18} />
            )}
          </button>

        </div>
      </div>

      <p className="text-center text-xs text-muted mt-3">
        AI-generated answers should be checked against
        their sources.
      </p>

    </div>
  );
}