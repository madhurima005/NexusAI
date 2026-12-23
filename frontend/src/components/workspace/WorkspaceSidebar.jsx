import { useSelector, useDispatch } from "react-redux";
import { Link } from "react-router-dom";

import {
  Plus,
  MessageSquare,
  ArrowLeft,
  Loader2,
} from "lucide-react";

import { toast } from "sonner";

import {
  addConversation,
  setActiveConversation,
} from "../../features/conversation/conversationSlice";

export default function WorkspaceSidebar() {
  const dispatch = useDispatch();

  const { user } = useSelector(
    (state) => state.auth
  );

 const {
  workspaceId,
  conversations,
  activeConversationId,
  loading,
  creating,
  error,
  sending,
} = useSelector((state) => state.conversation);

  const handleCreate = async () => {
    if (!workspaceId || creating || loading || sending) return;
    try {
      await dispatch(
        addConversation({
          workspaceId,
          title: "New Conversation",
        })
      ).unwrap();

    } catch (error) {
      toast.error(
        typeof error === "string"
          ? error
          : "Unable to create conversation."
      );
    }
  };

  return (
    <aside className="w-full h-full bg-surface
      border-r border-border flex flex-col p-4">

      {/* Dashboard link */}
      <Link
        to="/dashboard"
        className="flex items-center gap-2
          text-xs text-muted hover:text-primary mb-6"
      >
        <ArrowLeft size={15} />
        All workspaces
      </Link>

      {/* New conversation */}
      <button
        onClick={handleCreate}
        disabled={creating || loading || !workspaceId || sending}
        className="flex items-center justify-center
          gap-2 bg-primary text-white rounded-lg
          py-3 text-sm hover:bg-primary-light
          disabled:opacity-50 transition-colors"
      >

        {creating ? (
          <Loader2 size={17} className="animate-spin" />
        ) : (
          <Plus size={17} />
        )}

        {creating ? "Creating..." : "New conversation"}

      </button>

      {/* Conversation list */}
      <div className="flex-1 min-h-0 overflow-y-auto mt-8">

        <h3 className="text-xs font-semibold
          uppercase tracking-wider text-muted mb-4">

          Conversations

        </h3>

        {loading ? (
          <div className="flex justify-center py-6">

            <Loader2
              size={20}
              className="animate-spin text-primary"
            />

          </div>

        ) : error ? (
          <p className="text-xs text-red-600">
            {error}
          </p>

        ) : conversations.length === 0 ? (
          <p className="text-xs text-muted">
            No conversations yet.
          </p>

        ) : (
          <div className="space-y-1">

           {conversations.map((conversation) => {
  const active =
    activeConversationId === conversation.id;

  return (
    <button
      key={conversation.id}
      disabled={sending}
      onClick={() => {
        if (!active) {
          dispatch(
            setActiveConversation(conversation.id)
          );
        }
      }}
      className={`w-full flex items-center
        gap-3 rounded-lg px-3 py-3
        text-left text-xs transition-colors
        disabled:opacity-50
        ${
          active
            ? "bg-primary/10 text-primary font-medium"
            : "text-muted hover:bg-surface-light"
        }`}
    >
      <MessageSquare
        size={16}
        className="shrink-0"
      />

      <span className="truncate">
        {conversation.title}
      </span>
    </button>
  );
})}
</div>
        )}

      </div>

      {/* User information */}
      <div className="border-t border-border pt-4
        flex items-center gap-3">

        <div className="w-9 h-9 shrink-0 rounded-full
          bg-primary text-white flex items-center
          justify-center text-sm">

          {user?.name?.charAt(0)?.toUpperCase() || "U"}

        </div>

        <div className="min-w-0">

          <p className="text-xs font-medium truncate">
            {user?.name}
          </p>

          <p className="text-xs text-muted truncate">
            {user?.email}
          </p>

        </div>

      </div>

    </aside>
  );
}