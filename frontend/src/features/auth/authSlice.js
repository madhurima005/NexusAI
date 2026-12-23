import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";

import {
  registerUser,
  loginUser,
  getCurrentUser,
  logoutUser,
} from "../../api/authApi";

const getError = (error) => {
  const detail = error.response?.data?.detail;

  return typeof detail === "string"
    ? detail
    : "Something went wrong. Please try again.";
};

// Registration
export const register = createAsyncThunk(
  "auth/register",
  async (userData, { rejectWithValue }) => {
    try {
      return await registerUser(userData);
    } catch (error) {
      return rejectWithValue(getError(error));
    }
  }
);

// Login
export const login = createAsyncThunk(
  "auth/login",
  async (credentials, { rejectWithValue }) => {
    try {
      const data = await loginUser(credentials);

      localStorage.setItem("access_token", data.access_token);

      const user = await getCurrentUser();

      return user;
    } catch (error) {
      localStorage.removeItem("access_token");
      return rejectWithValue(getError(error));
    }
  }
);

// Restore authentication after page refresh
export const restoreSession = createAsyncThunk(
  "auth/restoreSession",
  async (_, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem("access_token");

      if (!token) return null;

      return await getCurrentUser();
    } catch (error) {
      if ([401, 403].includes(error.response?.status)) {
        localStorage.removeItem("access_token");
      }

      return rejectWithValue(getError(error));
    }
  }
);

// Logout
export const logout = createAsyncThunk(
  "auth/logout",
  async () => {
    try {
      await logoutUser();
    } finally {
      localStorage.removeItem("access_token");
    }
  }
);

const initialState = {
  user: null,
  isAuthenticated: false,
  loading: false,
  initialized: false,
  error: null,
};

const authSlice = createSlice({
  name: "auth",
  initialState,

  reducers: {
    clearError: (state) => {
      state.error = null;
    },
  },

  extraReducers: (builder) => {
    builder

      // Registration
      .addCase(register.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(register.fulfilled, (state) => {
        state.loading = false;
      })
      .addCase(register.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Login
      .addCase(login.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(login.fulfilled, (state, action) => {
        state.loading = false;
        state.user = action.payload;
        state.isAuthenticated = true;
        state.initialized = true;
      })
      .addCase(login.rejected, (state, action) => {
        state.loading = false;
        state.user = null;
        state.isAuthenticated = false;
        state.error = action.payload;
      })

      // Restore session
      .addCase(restoreSession.pending, (state) => {
        state.initialized = false;
      })
      .addCase(restoreSession.fulfilled, (state, action) => {
        state.user = action.payload;
        state.isAuthenticated = Boolean(action.payload);
        state.initialized = true;
      })
      .addCase(restoreSession.rejected, (state) => {
        state.user = null;
        state.isAuthenticated = false;
        state.initialized = true;
      })

      // Logout
      .addCase(logout.fulfilled, resetAuth)
      .addCase(logout.rejected, resetAuth);
  },
});

function resetAuth(state) {
  state.user = null;
  state.isAuthenticated = false;
  state.loading = false;
  state.initialized = true;
  state.error = null;
}

export const { clearError } = authSlice.actions;

export default authSlice.reducer;