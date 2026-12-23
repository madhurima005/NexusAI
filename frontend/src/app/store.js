import { configureStore } from "@reduxjs/toolkit";

import authReducer from "../features/auth/authSlice";
import workspaceReducer from "../features/workspace/workspaceSlice";
import documentReducer from "../features/documents/documentSlice";
import conversationReducer from "../features/conversation/conversationSlice";

export const store = configureStore({
  reducer: {
    auth: authReducer,
    workspace: workspaceReducer,
    documents: documentReducer,
    conversation: conversationReducer,
  },
});