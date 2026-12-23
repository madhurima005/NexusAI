import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import { Loader2, ArrowLeft } from "lucide-react";

import { getWorkspace } from "../api/workspaceApi";

import WorkspaceHeader from "../components/workspace/WorkspaceHeader";
import WorkspaceSidebar from "../components/workspace/WorkspaceSidebar";
import ChatPanel from "../components/chat/ChatPanel";
import DocumentPanel from "../components/documents/DocumentPanel";

import useDocumentPolling from "../hooks/useDocumentPolling";

import {
  fetchDocuments,
  clearDocuments,
} from "../features/documents/documentSlice";

import {
  fetchConversations,
  clearConversations,
  fetchMessages,
} from "../features/conversation/conversationSlice";

export default function Workspace() {
  const { id } = useParams();
  const dispatch = useDispatch();

  const {
    activeConversationId,
    workspaceId: conversationWorkspaceId,
  } = useSelector((state) => state.conversation);

  useDocumentPolling(id);

  // Workspace state
  const [workspace, setWorkspace] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Responsive layout state
  const [screenWidth, setScreenWidth] = useState(
    () => window.innerWidth
  );

  const [leftOpen, setLeftOpen] = useState(
    () => window.innerWidth >= 1024
  );

  const [rightOpen, setRightOpen] = useState(
    () => window.innerWidth >= 1280
  );

  const leftIsDrawer = screenWidth < 1024;
  const rightIsDrawer = screenWidth < 1280;

  const showOverlay =
    (leftOpen && leftIsDrawer) ||
    (rightOpen && rightIsDrawer);

  // Handle screen resizing
  useEffect(() => {
    const handleResize = () => {
      setScreenWidth(window.innerWidth);
    };

    window.addEventListener("resize", handleResize);

    return () => {
      window.removeEventListener("resize", handleResize);
    };
  }, []);

  // Reset panel layout when crossing breakpoints
  useEffect(() => {
    setLeftOpen(!leftIsDrawer);
    setRightOpen(!rightIsDrawer);
  }, [leftIsDrawer, rightIsDrawer]);

  // Load workspace
  useEffect(() => {
    let active = true;

    const loadWorkspace = async () => {
      setLoading(true);
      setError(null);
      setWorkspace(null);

      try {
        const data = await getWorkspace(id);

        if (active) {
          setWorkspace(data);
        }
      } catch {
        if (active) {
          setError("Unable to access this workspace.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    loadWorkspace();

    return () => {
      active = false;
    };
  }, [id]);

  // Load documents
  useEffect(() => {
    if (!workspace || workspace.id !== id) return;

    dispatch(fetchDocuments(id));

    return () => {
      dispatch(clearDocuments());
    };
  }, [id, workspace, dispatch]);

  // Load conversations
  useEffect(() => {
    if (!workspace || workspace.id !== id) return;

    dispatch(fetchConversations(id));

    return () => {
      dispatch(clearConversations());
    };
  }, [id, workspace, dispatch]);

  // Load selected conversation messages
  useEffect(() => {
    if (
      !workspace ||
      workspace.id !== id ||
      !activeConversationId ||
      conversationWorkspaceId !== id
    ) {
      return;
    }

    dispatch(
      fetchMessages({
        workspaceId: id,
        conversationId: activeConversationId,
      })
    );
  }, [
    id,
    workspace,
    activeConversationId,
    conversationWorkspaceId,
    dispatch,
  ]);

  // Close conversation drawer after selecting a chat
  useEffect(() => {
    if (activeConversationId && leftIsDrawer) {
      setLeftOpen(false);
    }
  }, [activeConversationId, leftIsDrawer]);

  // Close overlay drawers
  const closeDrawers = () => {
    if (leftIsDrawer) {
      setLeftOpen(false);
    }

    if (rightIsDrawer) {
      setRightOpen(false);
    }
  };

  // Close drawers using Escape
  useEffect(() => {
    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        if (leftIsDrawer) {
          setLeftOpen(false);
        }

        if (rightIsDrawer) {
          setRightOpen(false);
        }
      }
    };

    window.addEventListener("keydown", handleKeyDown);

    return () => {
      window.removeEventListener(
        "keydown",
        handleKeyDown
      );
    };
  }, [leftIsDrawer, rightIsDrawer]);

  // Toggle conversation panel
  const toggleLeft = () => {
    setLeftOpen((previous) => !previous);

    if (rightIsDrawer) {
      setRightOpen(false);
    }
  };

  // Toggle document panel
  const toggleRight = () => {
    setRightOpen((previous) => !previous);

    if (leftIsDrawer) {
      setLeftOpen(false);
    }
  };

  // Loading state
  if (loading) {
    return (
      <div className="h-dvh flex flex-col
        items-center justify-center gap-4
        bg-background">

        <Loader2
          size={30}
          className="animate-spin text-primary"
        />

        <p className="text-sm text-muted">
          Loading workspace...
        </p>

      </div>
    );
  }

  // Error state
  if (error || !workspace || workspace.id !== id) {
    return (
      <div className="h-dvh flex flex-col
        items-center justify-center gap-5
        p-6 text-center bg-background">

        <h1 className="font-editorial text-3xl text-ink">
          Workspace unavailable
        </h1>

        <p className="text-sm text-muted">
          {error || "Unable to load this workspace."}
        </p>

        <Link
          to="/dashboard"
          className="flex items-center gap-2
            text-primary text-sm
            border border-border rounded-lg
            px-4 py-2 hover:bg-surface"
        >
          <ArrowLeft size={16} />
          Back to dashboard
        </Link>

      </div>
    );
  }

  // Workspace layout
  return (
    <div className="h-dvh w-full flex flex-col
      overflow-hidden bg-background">

      {/* Workspace header */}
      <div className="shrink-0 min-w-0">

        <WorkspaceHeader
          workspace={workspace}
          leftOpen={leftOpen}
          rightOpen={rightOpen}
          toggleLeft={toggleLeft}
          toggleRight={toggleRight}
        />

      </div>

      <main className="flex flex-1 min-h-0
        min-w-0 relative overflow-hidden">

        {/* Shared mobile overlay */}
        {showOverlay && (
          <button
            type="button"
            aria-label="Close sidebar"
            onClick={closeDrawers}
            className="absolute inset-0
              bg-black/30 backdrop-blur-[1px]
              z-20"
          />
        )}

        {/* Conversation sidebar */}
        {leftOpen && (
          <aside
            aria-label="Conversations"
            className="absolute lg:relative
              left-0 top-0 bottom-0 z-30
              w-[280px] lg:w-[250px]
              max-w-[85vw] shrink-0
              min-h-0 flex flex-col
              overflow-hidden bg-surface
              border-r border-border
              shadow-xl lg:shadow-none"
          >

            <WorkspaceSidebar />

          </aside>
        )}

        {/* Central chat panel */}
        <div className="flex flex-1
          min-w-0 min-h-0 overflow-hidden">

          <ChatPanel />

        </div>

        {/* Document sidebar */}
        {rightOpen && (
          <aside
            aria-label="Workspace documents"
            className="absolute xl:relative
              right-0 top-0 bottom-0 z-30
              w-[320px] xl:w-[290px]
              max-w-[90vw] shrink-0
              min-h-0 flex flex-col
              overflow-hidden bg-surface
              border-l border-border
              shadow-xl xl:shadow-none"
          >

            <DocumentPanel />

          </aside>
        )}

      </main>
    </div>
  );
}