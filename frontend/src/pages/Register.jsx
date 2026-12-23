import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link, useNavigate } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { toast } from "sonner";

import AuthLayout from "../components/layout/AuthLayout";
import FormInput from "../components/ui/FormInput";
import { register } from "../features/auth/authSlice";

export default function Register() {
  const dispatch = useDispatch();
  const navigate = useNavigate();

  const { loading } = useSelector((state) => state.auth);

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    confirmPassword: "",
  });

  const handleChange = (e) => {
    setForm((prev) => ({
      ...prev,
      [e.target.name]: e.target.value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (form.password !== form.confirmPassword) {
      toast.error("Passwords do not match");
      return;
    }

    if (form.password.length < 8) {
      toast.error("Password must contain at least 8 characters");
      return;
    }

    try {
      await dispatch(
        register({
          name: form.name.trim(),
          email: form.email.trim(),
          password: form.password,
        })
      ).unwrap();

      toast.success("Account created successfully");

      navigate("/login", { replace: true });

    } catch (error) {
      toast.error(error || "Registration failed");
    }
  };

  return (
    <AuthLayout
      title="Start your research."
      subtitle="Create your NexusAI account."
    >
      <form onSubmit={handleSubmit} className="space-y-5">

        <FormInput
          label="Full name"
          name="name"
          placeholder="Your full name"
          value={form.name}
          onChange={handleChange}
          autoComplete="name"
          required
        />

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
          placeholder="At least 8 characters"
          value={form.password}
          onChange={handleChange}
          autoComplete="new-password"
          minLength={8}
          required
        />

        <FormInput
          label="Confirm password"
          type="password"
          name="confirmPassword"
          placeholder="Repeat your password"
          value={form.confirmPassword}
          onChange={handleChange}
          autoComplete="new-password"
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

          {loading ? "Creating account..." : "Create account"}
        </button>

      </form>

      <p className="text-center text-sm text-muted mt-6">
        Already have an account?{" "}

        <Link
          to="/login"
          className="text-primary font-medium hover:underline"
        >
          Sign in
        </Link>
      </p>
    </AuthLayout>
  );
}