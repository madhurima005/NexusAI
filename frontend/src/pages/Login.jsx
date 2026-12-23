import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link, useNavigate } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { toast } from "sonner";

import AuthLayout from "../components/layout/AuthLayout";
import FormInput from "../components/ui/FormInput";
import { login } from "../features/auth/authSlice";

export default function Login() {
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const { loading } = useSelector((state) => state.auth);

  const [form, setForm] = useState({
    email: "",
    password: "",
  });

  const handleChange = (e) => {
    setForm((prev) => ({
      ...prev,
      [e.target.name]: e.target.value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      await dispatch(login(form)).unwrap();

      toast.success("Welcome back!");

      navigate("/dashboard", { replace: true });

    } catch (error) {
      toast.error(error || "Login failed");
    }
  };

  return (
    <AuthLayout
      title="Welcome back."
      subtitle="Sign in to your research workspace."
    >
      <form onSubmit={handleSubmit} className="space-y-5">

        <FormInput
          label="Email address"
          type="email"
          name="email"
          placeholder="you@example.com"
          value={form.email}
          onChange={handleChange}
          autoComplete="email"
          required
        />

        <FormInput
          label="Password"
          type="password"
          name="password"
          placeholder="Enter your password"
          value={form.password}
          onChange={handleChange}
          autoComplete="current-password"
          required
        />

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-primary text-white rounded-lg
            py-3 text-sm font-medium hover:bg-primary-light
            disabled:opacity-60 disabled:cursor-not-allowed
            flex items-center justify-center gap-2 transition"
        >
          {loading && (
            <Loader2 size={17} className="animate-spin" />
          )}

          {loading ? "Signing in..." : "Sign in"}
        </button>

      </form>

      <p className="text-center text-sm text-muted mt-6">
        Don't have an account?{" "}

        <Link
          to="/register"
          className="text-primary font-medium hover:underline"
        >
          Create account
        </Link>
      </p>
    </AuthLayout>
  );
}