import {
  createSlice,
  createAsyncThunk,
} from "@reduxjs/toolkit";

import {
  getConversations,
  createConversation,
  getMessages,
  sendMessage,
} from "../../api/conversationApi";

import { logout } from "../auth/authSlice";

const getError = (error) => {
  const detail = error.response?.data?.detail;

  return typeof detail === "string"
    ? detail
    : "Conversation operation failed.";
};

// =========================
// ASYNC THUNKS
// =========================

// Fetch conversations
export const fetchConversations = createAsyncThunk(
  "conversation/fetchAll",
  async (workspaceId, { rejectWithValue }) => {
    try {
      return await getConversations(workspaceId);
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

// Create conversation
export const addConversation = createAsyncThunk(
  "conversation/create",
  async ({ workspaceId, title }, { rejectWithValue }) => {
    try {
      return await createConversation(workspaceId, {
        title,
      });
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

// Fetch message history
export const fetchMessages = createAsyncThunk(
  "conversation/fetchMessages",
  async (
    { workspaceId, conversationId },
    { rejectWithValue }
  ) => {
    try {
      return await getMessages(
        workspaceId,
        conversationId
      );
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

// Synchronous message API
export const sendConversationMessage = createAsyncThunk(
  "conversation/sendMessage",
  async (
    { workspaceId, conversationId, message, strategy },
    { rejectWithValue }
  ) => {
    try {
      return await sendMessage(
        workspaceId,
        conversationId,
        message,
        strategy
      );
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  },
  {
    condition: (
      { workspaceId, conversationId, message },
      { getState }
    ) => {
      const state = getState().conversation;

      return (
        !state.sending &&
        !state.loadingMessages &&
        !state.creating &&
        !state.messageError &&
        state.workspaceId === workspaceId &&
        state.activeConversationId === conversationId &&
        Boolean(conversationId) &&
        Boolean(message?.trim())
      );
    },
  }
);

// =========================
// INITIAL STATE
// =========================

const initialState = {
  workspaceId: null,
  conversations: [],
  activeConversationId: null,
  messages: [],

  loading: false,
  creating: false,
  loadingMessages: false,
  sending: false,

  listRequestId: null,
  messageRequestId: null,
  sendRequestId: null,

  error: null,
  messageError: null,
  sendError: null,

  metrics: null,

  // SSE state
  agentProgress: [],
  terminationReason: null,
};

// Reset execution information
const resetExecution = (state) => {
  state.sendError = null;
  state.metrics = null;
  state.agentProgress = [];
  state.terminationReason = null;
};

// =========================
// CONVERSATION SLICE
// =========================

const conversationSlice = createSlice({
  name: "conversation",
  initialState,

  reducers: {
    // Select conversation
    setActiveConversation: (state, action) => {
      if (state.sending || state.creating) return;

      if (state.activeConversationId === action.payload) {
        return;
      }

      state.activeConversationId = action.payload;
      state.messages = [];

      state.loadingMessages = false;
      state.messageRequestId = null;
      state.messageError = null;

      resetExecution(state);
    },

    // Clear workspace conversation state
    clearConversations: () => initialState,

    // =========================
    // SSE STREAM STARTED
    // =========================

    streamStarted: (state, action) => {
      const {
        workspaceId,
        conversationId,
        message,
        requestId,
      } = action.payload;

      if (
        state.sending ||
        state.creating ||
        state.loadingMessages ||
        state.messageError ||
        state.workspaceId !== workspaceId ||
        state.activeConversationId !== conversationId
      ) {
        return;
      }

      resetExecution(state);

      state.sending = true;
      state.sendRequestId = requestId;

      // Display user message immediately
      state.messages.push({
        role: "human",
        content: message,
      });
    },

    // =========================
    // SSE AGENT PROGRESS
    // =========================

    streamProgress: (state, action) => {
      const { requestId, data } = action.payload;

      if (state.sendRequestId !== requestId) {
        return;
      }

      state.agentProgress.push({
        agent: data.agent,
        status: data.status,
      });
    },

    // =========================
    // SSE STREAM COMPLETED
    // =========================

    streamCompleted: (state, action) => {
      const { requestId, data } = action.payload;

      if (state.sendRequestId !== requestId) {
        return;
      }

      state.sending = false;
      state.sendRequestId = null;

      // Store generated answer
      state.messages.push({
        role: "ai",
        content: data.answer,
      });

      // Store execution metrics
      state.metrics = data.metrics ?? null;

      state.terminationReason =
        data.termination_reason ?? null;
    },

    // =========================
    // SSE STREAM FAILED
    // =========================

    streamFailed: (state, action) => {
      const { requestId, error } = action.payload;

      if (state.sendRequestId !== requestId) {
        return;
      }

      state.sending = false;
      state.sendRequestId = null;

      state.sendError =
        error || "Agent execution failed.";
    },
  },

  extraReducers: (builder) => {
    builder

      // =========================
      // FETCH CONVERSATIONS
      // =========================

      .addCase(fetchConversations.pending, (state, action) => {
        if (state.workspaceId !== action.meta.arg) {
          Object.assign(state, initialState);
        }

        state.workspaceId = action.meta.arg;
        state.listRequestId = action.meta.requestId;
        state.loading = true;
        state.error = null;
      })

      .addCase(fetchConversations.fulfilled, (state, action) => {
        if (state.listRequestId !== action.meta.requestId) {
          return;
        }

        state.loading = false;
        state.listRequestId = null;
        state.conversations = action.payload;
      })

      .addCase(fetchConversations.rejected, (state, action) => {
        if (state.listRequestId !== action.meta.requestId) {
          return;
        }

        state.loading = false;
        state.listRequestId = null;
        state.error = action.payload;
      })

      // =========================
      // CREATE CONVERSATION
      // =========================

      .addCase(addConversation.pending, (state, action) => {
        if (
          state.workspaceId !== action.meta.arg.workspaceId
        ) {
          return;
        }

        state.creating = true;
      })

      .addCase(addConversation.fulfilled, (state, action) => {
        if (
          state.workspaceId !== action.meta.arg.workspaceId
        ) {
          return;
        }

        state.creating = false;
        state.conversations.unshift(action.payload);

        state.activeConversationId = action.payload.id;
        state.messages = [];

        state.loadingMessages = false;
        state.messageRequestId = null;
        state.messageError = null;

        resetExecution(state);
      })

      .addCase(addConversation.rejected, (state, action) => {
        if (
          state.workspaceId !== action.meta.arg.workspaceId
        ) {
          return;
        }

        state.creating = false;
      })

      // =========================
      // FETCH MESSAGE HISTORY
      // =========================

      .addCase(fetchMessages.pending, (state, action) => {
        const { workspaceId, conversationId } =
          action.meta.arg;

        if (
          state.workspaceId !== workspaceId ||
          state.activeConversationId !== conversationId
        ) {
          return;
        }

        state.loadingMessages = true;
        state.messageRequestId = action.meta.requestId;
        state.messageError = null;
      })

      .addCase(fetchMessages.fulfilled, (state, action) => {
        if (
          state.messageRequestId !== action.meta.requestId
        ) {
          return;
        }

        state.loadingMessages = false;
        state.messageRequestId = null;
        state.messages = action.payload;
      })

      .addCase(fetchMessages.rejected, (state, action) => {
        if (
          state.messageRequestId !== action.meta.requestId
        ) {
          return;
        }

        state.loadingMessages = false;
        state.messageRequestId = null;
        state.messageError = action.payload;
      })

      // =========================
      // SYNCHRONOUS SEND MESSAGE
      // =========================

      .addCase(
        sendConversationMessage.pending,
        (state, action) => {
          const {
            workspaceId,
            conversationId,
            message,
          } = action.meta.arg;

          if (
            state.workspaceId !== workspaceId ||
            state.activeConversationId !== conversationId
          ) {
            return;
          }

          resetExecution(state);

          state.sending = true;
          state.sendRequestId = action.meta.requestId;

          state.messages.push({
            role: "human",
            content: message,
          });
        }
      )

      .addCase(
        sendConversationMessage.fulfilled,
        (state, action) => {
          if (
            state.sendRequestId !== action.meta.requestId
          ) {
            return;
          }

          state.sending = false;
          state.sendRequestId = null;

          const { workspaceId, conversationId } =
            action.meta.arg;

          if (
            state.workspaceId !== workspaceId ||
            state.activeConversationId !== conversationId
          ) {
            return;
          }

          state.messages.push({
            role: "ai",
            content: action.payload.answer,
          });

          state.metrics =
            action.payload.metrics ?? null;

          state.terminationReason =
            action.payload.termination_reason ?? null;
        }
      )

      .addCase(
        sendConversationMessage.rejected,
        (state, action) => {
          if (
            state.sendRequestId !== action.meta.requestId
          ) {
            return;
          }

          state.sending = false;
          state.sendRequestId = null;

          const { workspaceId, conversationId } =
            action.meta.arg;

          if (
            state.workspaceId !== workspaceId ||
            state.activeConversationId !== conversationId
          ) {
            return;
          }

          state.sendError =
            action.payload ||
            "Unable to generate an answer.";
        }
      )

      // =========================
      // LOGOUT
      // =========================

      .addCase(logout.fulfilled, () => initialState)
      .addCase(logout.rejected, () => initialState);
  },
});

// =========================
// EXPORT ACTIONS
// =========================

export const {
  setActiveConversation,
  clearConversations,
  streamStarted,
  streamProgress,
  streamCompleted,
  streamFailed,
} = conversationSlice.actions;

export default conversationSlice.reducer;