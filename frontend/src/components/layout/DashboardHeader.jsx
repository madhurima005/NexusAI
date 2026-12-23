import { Link, useNavigate } from "react-router-dom";
import { useSelector, useDispatch } from "react-redux";
import { LogOut } from "lucide-react";
import { logout } from "../../features/auth/authSlice";

export default function DashboardHeader() {
  const { user } = useSelector((state) => state.auth);

  const dispatch = useDispatch();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await dispatch(logout());
    navigate("/login", { replace: true });
  };

  return (
    <header className="bg-background border-b border-border">

      <nav className="max-w-7xl mx-auto px-6 h-18
        flex items-center justify-between">

        <Link to="/dashboard" className="font-editorial text-4xl">
          nexus<span className="text-primary">.</span>
        </Link>

        <div className="flex items-center gap-5">

          <div className="flex items-center gap-3">

            <div className="w-9 h-9 rounded-full bg-primary/10
              text-primary flex items-center justify-center
              font-semibold">
              {user?.name?.charAt(0).toUpperCase() || "U"}
            </div>

            <div className="hidden sm:block">
              <p className="text-sm font-medium">
                {user?.name}
              </p>

              <p className="text-xs text-muted">
                {user?.email}
              </p>
            </div>

          </div>

          <button
            onClick={handleLogout}
            title="Sign out"
            aria-label="Sign out"
            className="text-muted hover:text-ink p-2"
          >
            <LogOut size={19} />
          </button>

        </div>
      </nav>
    </header>
  );
}