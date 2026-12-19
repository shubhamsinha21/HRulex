
import {
  BrainCircuit,
  Network,
  Database,
  ShieldCheck,
  Globe,
  RefreshCw,
  Sparkles,
  Plus,
  MessageSquareText,
  ChevronRight,
  Clock3,
  LogOut,
  UserRound,
} from 'lucide-react'

const workflowSteps = [
  { icon: Network, label: 'Route question', color: 'text-emerald-400', bg: 'bg-emerald-400/10' },
  { icon: Database, label: 'Retrieve private KB', color: 'text-teal-300', bg: 'bg-teal-400/10' },
  { icon: ShieldCheck, label: 'Grade evidence', color: 'text-lime-300', bg: 'bg-lime-400/10' },
  { icon: Globe, label: 'Web fallback if weak', color: 'text-amber-300', bg: 'bg-amber-400/10' },
  { icon: RefreshCw, label: 'Rewrite & retry', color: 'text-orange-300', bg: 'bg-orange-400/10' },
  { icon: BrainCircuit, label: 'Grounded answer', color: 'text-yellow-300', bg: 'bg-yellow-400/10' },
]

/** Displays HRULEX navigation and workflow information.
 * Shows account details and role-based document upload controls.
 */
function Sidebar({
  onOpenUpload,
  canUpload = false,
  currentUser,
  onLogout,
  sessions = [],
  activeSessionId,
  onNewChat,
  onSelectSession,
}) {
  return (
    <aside className="relative flex h-full w-67.5 shrink-0 flex-col overflow-hidden border-r border-emerald-900/40 bg-[#091a13]">

      {/* Ambient background */}
      <div className="pointer-events-none absolute -left-24 -top-24 h-64 w-64 rounded-full bg-emerald-500/10 blur-[100px]" />
      <div className="pointer-events-none absolute -bottom-20 -right-24 h-56 w-56 rounded-full bg-amber-500/6 blur-[100px]" />

      {/* Brand */}
      <div className="relative px-6 pb-5 pt-7">
        <div className="mb-7 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-emerald-400/25 bg-linear-to-br from-emerald-400/20 to-amber-400/10 shadow-lg shadow-emerald-950/40">
            <BrainCircuit size={24} className="text-emerald-300" />
          </div>

          <div>
            <h1 className="text-xl font-bold tracking-[0.12em] text-white">
              HRULEX
            </h1>
            <p className="text-[10px] font-medium tracking-[0.2em] text-emerald-200/45">
              INTELLIGENT HR ASSISTANT
            </p>
          </div>
        </div>

        <div className="inline-flex items-center gap-2 rounded-full border border-amber-400/20 bg-amber-400/[0.07] px-3 py-1.5">
          <Sparkles size={12} className="text-amber-300" />
          <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-amber-200">
            FDE Project
          </span>
        </div>

        <h2 className="mt-5 text-[25px] font-semibold leading-tight tracking-tight text-white">
          HR Policy
          <br />
          <span className="bg-linear-to-r from-emerald-300 via-teal-200 to-amber-300 bg-clip-text text-transparent">
            Agentic RAG
          </span>
        </h2>

        <p className="mt-3 text-[12px] leading-[1.8] text-emerald-100/50">
          Private company HR knowledge first. External web intelligence only
          when internal evidence is insufficient.
        </p>
      </div>

      {/* New conversation */}
      <div className="relative px-4 pb-4">
        <button
          type="button"
          onClick={onNewChat}
          className="flex w-full items-center gap-3 rounded-xl border border-emerald-400/25 bg-emerald-400/10 px-4 py-3 text-left transition hover:border-emerald-300/40 hover:bg-emerald-400/15"
        >
          <Plus size={17} className="text-emerald-300" />
          <span className="text-xs font-semibold text-emerald-50">
            New Conversation
          </span>
        </button>
      </div>

      {/* Conversation history */}
      <div className="relative min-h-0 flex-1 overflow-y-auto px-4 pb-4">
        <div className="mb-3 flex items-center justify-between px-1">
          <div className="flex items-center gap-2">
            <Clock3 size={13} className="text-emerald-300/60" />
            <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-emerald-200/45">
              Recent Conversations
            </p>
          </div>

          <span className="text-[10px] text-emerald-100/30">
            {sessions.length}
          </span>
        </div>

        {sessions.length === 0 ? (
          <p className="rounded-xl border border-emerald-900/30 bg-[#10271d]/40 px-3 py-4 text-center text-[11px] text-emerald-100/35">
            Your conversations will appear here.
          </p>
        ) : (
          <div className="space-y-1">
            {sessions.map((session) => {
              const isActive = session.id === activeSessionId

              return (
                <button
                  key={session.id}
                  type="button"
                  onClick={() => onSelectSession(session.id)}
                  className={`group flex w-full items-center gap-2 rounded-xl px-3 py-3 text-left transition ${
                    isActive
                      ? 'border border-emerald-400/20 bg-emerald-400/10'
                      : 'border border-transparent hover:bg-emerald-400/5'
                  }`}
                >
                  <MessageSquareText
                    size={14}
                    className={`shrink-0 ${
                      isActive
                        ? 'text-emerald-300'
                        : 'text-emerald-100/40'
                    }`}
                  />

                  <span
                    className={`min-w-0 flex-1 truncate text-[11px] ${
                      isActive
                        ? 'font-semibold text-emerald-50'
                        : 'text-emerald-100/65 group-hover:text-emerald-50'
                    }`}
                  >
                    {session.title || 'New conversation'}
                  </span>

                  <ChevronRight
                    size={13}
                    className="shrink-0 text-emerald-100/25 transition-transform group-hover:translate-x-0.5"
                  />
                </button>
              )
            })}
          </div>
        )}
      </div>

      {/* Workflow */}
      <div className="relative mx-4 rounded-2xl border border-emerald-800/35 bg-[#10271d]/75 p-4 shadow-xl shadow-black/20">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.17em] text-emerald-200/45">
              Architecture
            </p>
            <h3 className="mt-1 text-sm font-semibold text-emerald-50">
              LangGraph Workflow
            </h3>
          </div>

          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-emerald-400/15 bg-emerald-400/10">
            <Network size={15} className="text-emerald-300" />
          </div>
        </div>

        <div className="space-y-1">
          {workflowSteps.map((step, index) => {
            const Icon = step.icon

            return (
              <div
                key={step.label}
                className="group flex items-center gap-3 rounded-xl px-2.5 py-2.5 transition-all duration-200 hover:bg-emerald-400/6"
              >
                <div className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-white/5 ${step.bg} transition-transform duration-200 group-hover:scale-110`}>
                  <Icon size={13} className={step.color} />
                </div>

                <span className="flex-1 text-[11px] font-medium text-emerald-50/75 transition-colors group-hover:text-white">
                  {step.label}
                </span>

                <span className="text-[10px] tabular-nums text-emerald-100/30">
                  0{index + 1}
                </span>
              </div>
            )
          })}
        </div>
      </div>

      {/* Account and actions */}
      <div className="relative mt-auto space-y-3 p-5">

        {canUpload && (
          <button
            type="button"
            onClick={onOpenUpload}
            className="group flex w-full items-center justify-between rounded-xl border border-emerald-400/25 bg-linear-to-r from-emerald-500/15 to-amber-500/[0.07] px-4 py-3.5 text-left transition-all duration-200 hover:border-amber-300/40 hover:from-emerald-500/25 hover:to-amber-500/15 hover:shadow-lg hover:shadow-emerald-950/30"
          >
            <div className="flex items-center gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-emerald-400/15 bg-emerald-400/10">
                <Plus size={17} className="text-emerald-300" />
              </div>

              <div>
                <p className="text-xs font-semibold text-emerald-50">
                  Add HR Document
                </p>
                <p className="mt-0.5 text-[10px] text-emerald-100/45">
                  Expand private knowledge
                </p>
              </div>
            </div>

            <ChevronRight
              size={15}
              className="text-amber-300/70 transition-transform group-hover:translate-x-1"
            />
          </button>
        )}

        {/* Logged-in user */}
        <div className="flex items-center gap-3 border-t border-emerald-900/50 pt-4">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-emerald-800/40 bg-[#153326]">
            <UserRound size={16} className="text-emerald-300" />
          </div>

          <div className="min-w-0 flex-1">
            <p className="truncate text-xs font-semibold text-emerald-50">
              {currentUser?.full_name || 'User'}
            </p>
            <p className="truncate text-[10px] text-emerald-100/45">
              {currentUser?.email}
            </p>
            <span className="mt-1 inline-block rounded-md border border-emerald-400/20 bg-emerald-400/10 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wider text-emerald-300">
              {currentUser?.role === 'hr_admin' ? 'HR Admin' : 'Employee'}
            </span>
          </div>

          <button
            type="button"
            onClick={onLogout}
            title="Sign out"
            aria-label="Sign out"
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-red-400/15 bg-red-400/5 text-red-300/70 transition hover:border-red-400/30 hover:bg-red-400/10 hover:text-red-300"
          >
            <LogOut size={16} />
          </button>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
