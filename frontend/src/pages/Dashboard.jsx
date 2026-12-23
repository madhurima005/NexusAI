import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Plus, Search, FolderOpen, Loader2 } from "lucide-react";

import DashboardHeader from "../components/layout/DashboardHeader";
import WorkspaceCard from "../components/workspace/WorkspaceCard";
import CreateWorkspaceModal from "../components/workspace/CreateWorkspaceModal";

import { fetchWorkspaces } from "../features/workspace/workspaceSlice"

export default function Dashboard() {
  const dispatch = useDispatch();

  const { user } = useSelector((state) => state.auth);

  const { workspaces, loading, error } = useSelector(
    (state) => state.workspace
  );

  const [showModal, setShowModal] = useState(false);
  const [search, setSearch] = useState("");

  useEffect(() => {
    dispatch(fetchWorkspaces());
  }, [dispatch]);

  const filteredWorkspaces = workspaces.filter((workspace) =>
    workspace.name.toLowerCase().includes(
      search.trim().toLowerCase()
    )
  );

  return (
    <div className="min-h-screen bg-background">

      <DashboardHeader />

      <main className="max-w-7xl mx-auto px-6 py-12">

        {/* Welcome section */}
        <div className="mb-12">

          <h1 className="font-editorial text-4xl md:text-5xl">
            Welcome back, {user?.name?.split(" ")[0] || "Researcher"}.
          </h1>

          <p className="text-muted text-sm mt-3">
            Manage your research and explore your knowledge bases.
          </p>

        </div>

        {/* Workspace heading */}
        <div className="flex flex-wrap items-center
          justify-between gap-4 mb-6">

          <div>
            <h2 className="text-xl font-semibold">
              Your workspaces
            </h2>

            <p className="text-sm text-muted mt-1">
              {workspaces.length} workspaces
            </p>
          </div>

          <button
            onClick={() => setShowModal(true)}
            className="bg-primary text-white px-5 py-3
              rounded-lg text-sm flex items-center gap-2"
          >
            <Plus size={18} />
            New workspace
          </button>

        </div>

        {/* Search */}
        <div className="relative max-w-sm mb-8">

          <Search
            size={18}
            className="absolute left-3 top-1/2
              -translate-y-1/2 text-muted"
          />

          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search workspaces..."
            aria-label="Search workspaces"
            className="w-full bg-white border border-border
              rounded-lg pl-10 pr-4 py-3 text-sm
              outline-none focus:border-primary"
          />

        </div>

        {/* Loading */}
        {loading ? (

          <div className="flex justify-center py-24">
            <Loader2
              size={30}
              className="animate-spin text-primary"
            />
          </div>

        ) : error ? (

          <div className="border border-border bg-white
            rounded-xl p-8 text-center">

            <p className="text-sm text-red-600">
              {error}
            </p>

            <button
              onClick={() => dispatch(fetchWorkspaces())}
              className="mt-4 text-primary text-sm font-medium"
            >
              Try again
            </button>

          </div>

        ) : workspaces.length === 0 ? (

          /* Empty state */
          <div className="border border-dashed border-border
            rounded-xl py-20 px-6 text-center">

            <FolderOpen
              size={42}
              className="mx-auto text-primary mb-5"
            />

            <h3 className="text-lg font-semibold">
              Start your first research project
            </h3>

            <p className="text-sm text-muted mt-3">
              Create a workspace to upload documents
              and start researching.
            </p>

            <button
              onClick={() => setShowModal(true)}
              className="bg-primary text-white px-5 py-3
                rounded-lg text-sm mt-6"
            >
              Create workspace
            </button>

          </div>

        ) : filteredWorkspaces.length === 0 ? (

          <p className="text-center text-muted py-16">
            No matching workspaces found.
          </p>

        ) : (

          /* Workspace grid */
          <div className="grid sm:grid-cols-2
            lg:grid-cols-3 gap-5">

            {filteredWorkspaces.map((workspace) => (
              <WorkspaceCard
                key={workspace.id}
                workspace={workspace}
              />
            ))}

            {!search.trim() && (
              <button
                onClick={() => setShowModal(true)}
                className="border border-dashed border-border
                  rounded-xl min-h-52 flex flex-col
                  items-center justify-center gap-3
                  hover:border-primary hover:bg-primary/5
                  transition"
              >
                <Plus size={30} className="text-primary" />

                <span className="text-sm font-medium">
                  Create workspace
                </span>
              </button>
            )}

          </div>

        )}

      </main>

      {showModal && (
        <CreateWorkspaceModal
          onClose={() => setShowModal(false)}
        />
      )}

    </div>
  );
}