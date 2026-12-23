import { useEffect, useRef } from "react";
import { useDispatch, useStore } from "react-redux";

import { streamMessage } from "../api/streamApi";

import {
  streamStarted,
  streamProgress,
  streamCompleted,
  streamFailed,
  fetchMessages,
  fetchConversations,
} from "../features/conversation/conversationSlice";

export default function useAgentStream() {
  const dispatch = useDispatch();
  const store = useStore();
  const controllerRef = useRef(null);

  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

  const send = async ({
    workspaceId,
    conversationId,
    message,
    strategy = "dense",
  }) => {
    const state = store.getState().conversation;

    if (
      controllerRef.current ||
      state.sending ||
      state.creating ||
      state.loadingMessages ||
      state.messageError ||
      state.workspaceId !== workspaceId ||
      state.activeConversationId !== conversationId ||
      !message.trim()
    ) {
      throw new Error("Conversation is not ready.");
    }

    const requestId = crypto.randomUUID();
    const controller = new AbortController();

    controllerRef.current = controller;

    dispatch(
      streamStarted({
        workspaceId,
        conversationId,
        message,
        requestId,
      })
    );

    try {
      await streamMessage({
        workspaceId,
        conversationId,
        message,
        strategy,
        signal: controller.signal,

        onEvent: (event, data) => {
          // Receive agent execution progress
          if (event === "progress") {
            dispatch(
              streamProgress({ requestId, data })
            );
          }

          // Receive final answer and metrics
          if (event === "completed") {
            dispatch(
              streamCompleted({ requestId, data })
            );

            const current =
              store.getState().conversation;

            // Refresh sidebar to display generated title
            if (
              !controller.signal.aborted &&
              current.workspaceId === workspaceId &&
              current.activeConversationId === conversationId
            ) {
              dispatch(fetchConversations(workspaceId));
            }
          }
        },
      });

    } catch (error) {
      dispatch(
        streamFailed({
          requestId,
          error:
            error.name === "AbortError"
              ? "Connection interrupted."
              : error.message,
        })
      );

      const current = store.getState().conversation;

      // Synchronize message history after failure
      if (
        !controller.signal.aborted &&
        current.workspaceId === workspaceId &&
        current.activeConversationId === conversationId
      ) {
        dispatch(
          fetchMessages({
            workspaceId,
            conversationId,
          })
        );
      }

      throw error;

    } finally {
      controllerRef.current = null;
    }
  };

  return { send };
}