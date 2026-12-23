import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";

import {
  getWorkspaces,
  createWorkspace,
} from "../../api/workspaceApi";

import { logout } from "../auth/authSlice";

const getError = (error) => {
  const detail = error.response?.data?.detail;

  return typeof detail === "string"
    ? detail
    : "Something went wrong. Please try again.";
};

export const fetchWorkspaces = createAsyncThunk(
  "workspace/fetchAll",
  async (_, { rejectWithValue }) => {
    try {
      return await getWorkspaces();
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

export const addWorkspace = createAsyncThunk(
  "workspace/create",
  async (workspaceData, { rejectWithValue }) => {
    try {
      return await createWorkspace(workspaceData);
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

const initialState = {
  workspaces: [],
  loading: false,
  creating: false,
  error: null,
};

const workspaceSlice = createSlice({
  name: "workspace",
  initialState,

  reducers: {},

  extraReducers: (builder) => {
    builder

      // Fetch workspaces
      .addCase(fetchWorkspaces.pending, (state) => {
        state.loading = true;
        state.error = null;
      })

      .addCase(fetchWorkspaces.fulfilled, (state, action) => {
        state.loading = false;
        state.workspaces = action.payload;
      })

      .addCase(fetchWorkspaces.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Create workspace
      .addCase(addWorkspace.pending, (state) => {
        state.creating = true;
      })

      .addCase(addWorkspace.fulfilled, (state, action) => {
        state.creating = false;
        state.workspaces.unshift(action.payload);
      })

      .addCase(addWorkspace.rejected, (state) => {
        state.creating = false;
      })

      // Clear workspace data on logout
      .addCase(logout.fulfilled, () => initialState)
      .addCase(logout.rejected, () => initialState);
  },
});

export default workspaceSlice.reducer;