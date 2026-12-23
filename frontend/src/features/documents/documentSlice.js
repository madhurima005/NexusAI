import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";

import {
  getDocuments,
  uploadDocument,
  getDocument,
  deleteDocument,
} from "../../api/documentApi";

import { logout } from "../auth/authSlice";

const getError = (error) => {
  const detail = error.response?.data?.detail;

  return typeof detail === "string"
    ? detail
    : "Document operation failed. Please try again.";
};

export const fetchDocuments = createAsyncThunk(
  "documents/fetchAll",
  async (workspaceId, { rejectWithValue }) => {
    try {
      return await getDocuments(workspaceId);
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

export const addDocument = createAsyncThunk(
  "documents/upload",
  async ({ workspaceId, file }, { rejectWithValue }) => {
    try {
      return await uploadDocument(workspaceId, file);
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

export const fetchDocumentStatus = createAsyncThunk(
  "documents/fetchStatus",
  async (
    { workspaceId, documentId },
    { rejectWithValue }
  ) => {
    try {
      return await getDocument(workspaceId, documentId);
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

export const removeDocument = createAsyncThunk(
  "documents/delete",
  async (
    { workspaceId, documentId },
    { rejectWithValue }
  ) => {
    try {
      return await deleteDocument(workspaceId, documentId);
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

const initialState = {
  workspaceId: null,
  documents: [],
  loading: false,
  uploading: false,
  deletingIds: [],
  error: null,
  requestId: null,
};

const documentSlice = createSlice({
  name: "documents",
  initialState,

  reducers: {
    clearDocuments: () => initialState,

    clearDocumentError: (state) => {
      state.error = null;
    },
  },

  extraReducers: (builder) => {
    builder

      // Fetch documents
      .addCase(fetchDocuments.pending, (state, action) => {
        const workspaceId = action.meta.arg;

        if (state.workspaceId !== workspaceId) {
          Object.assign(state, initialState);
        }

        state.workspaceId = workspaceId;
        state.requestId = action.meta.requestId;
        state.loading = true;
        state.error = null;
      })

      .addCase(fetchDocuments.fulfilled, (state, action) => {
        if (state.requestId !== action.meta.requestId) return;

        state.documents = action.payload;
        state.loading = false;
        state.requestId = null;
      })

      .addCase(fetchDocuments.rejected, (state, action) => {
        if (state.requestId !== action.meta.requestId) return;

        state.loading = false;
        state.error = action.payload;
        state.requestId = null;
      })

      // Upload document
      .addCase(addDocument.pending, (state, action) => {
        if (state.workspaceId !== action.meta.arg.workspaceId) return;

        state.uploading = true;
      })

      .addCase(addDocument.fulfilled, (state, action) => {
        if (state.workspaceId !== action.meta.arg.workspaceId) return;

        state.uploading = false;

        const document = action.payload.document;

        const index = state.documents.findIndex(
          (doc) => doc.id === document.id
        );

        if (index === -1) {
          state.documents.unshift(document);
        } else {
          state.documents[index] = document;
        }
      })

      .addCase(addDocument.rejected, (state, action) => {
        if (state.workspaceId !== action.meta.arg.workspaceId) return;

        state.uploading = false;
      })

      // Update indexing status
      .addCase(fetchDocumentStatus.fulfilled, (state, action) => {
        if (state.workspaceId !== action.meta.arg.workspaceId) return;

        const index = state.documents.findIndex(
          (doc) => doc.id === action.payload.id
        );

        if (index !== -1) {
          state.documents[index] = action.payload;
        }
      })

      // Delete document
      .addCase(removeDocument.pending, (state, action) => {
        if (state.workspaceId !== action.meta.arg.workspaceId) return;

        state.deletingIds.push(action.meta.arg.documentId);
      })

      .addCase(removeDocument.fulfilled, (state, action) => {
        if (state.workspaceId !== action.meta.arg.workspaceId) return;

        state.documents = state.documents.filter(
          (doc) => doc.id !== action.payload
        );

        state.deletingIds = state.deletingIds.filter(
          (id) => id !== action.payload
        );
      })

      .addCase(removeDocument.rejected, (state, action) => {
        if (state.workspaceId !== action.meta.arg.workspaceId) return;

        state.deletingIds = state.deletingIds.filter(
          (id) => id !== action.meta.arg.documentId
        );
      })

      // Clear data on logout
      .addCase(logout.fulfilled, () => initialState)
      .addCase(logout.rejected, () => initialState);
  },
});

export const {
  clearDocuments,
  clearDocumentError,
} = documentSlice.actions;

export default documentSlice.reducer;