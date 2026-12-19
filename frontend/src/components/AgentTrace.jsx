
import {
  Activity,
  BrainCircuit,
  CheckCircle2,
  Database,
  Globe,
  Search,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Workflow,
  Zap,
} from 'lucide-react'

const getStepStyle = (step) => {
  const value = step.toLowerCase()

  if (value.includes('web') || value.includes('tavily')) {
    return {
      icon: Globe,
      color: 'text-amber-300',
      background: 'bg-amber-400/10',
      border: 'border-amber-400/20',
    }
  }

  if (
    value.includes('retriev') ||
    value.includes('knowledge') ||
    value.includes('kb')
  ) {
    return {
      icon: Database,
      color: 'text-teal-300',
      background: 'bg-teal-400/10',
      border: 'border-teal-400/20',
    }
  }

  if (
    value.includes('grad') ||
    value.includes('evidence') ||
    value.includes('valid')
  ) {
    return {
      icon: ShieldCheck,
      color: 'text-lime-300',
      background: 'bg-lime-400/10',
      border: 'border-lime-400/20',
    }
  }

  if (value.includes('rewrit') || value.includes('retry')) {
    return {
      icon: RefreshCw,
      color: 'text-orange-300',
      background: 'bg-orange-400/10',
      border: 'border-orange-400/20',
    }
  }

  if (value.includes('route')) {
    return {
      icon: Workflow,
      color: 'text-emerald-300',
      background: 'bg-emerald-400/10',
      border: 'border-emerald-400/20',
    }
  }

  if (
    value.includes('generat') ||
    value.includes('answer') ||
    value.includes('ground')
  ) {
    return {
      icon: BrainCircuit,
      color: 'text-yellow-300',
      background: 'bg-yellow-400/10',
      border: 'border-yellow-400/20',
    }
  }

  return {
    icon: Activity,
    color: 'text-emerald-200/60',
    background: 'bg-emerald-400/[0.06]',
    border: 'border-emerald-400/10',
  }
}

function AgentTrace({ items = [], sourceUsed = '—', isRunning = false }) {
  return (
    <aside className="flex h-full w-77.5 shrink-0 flex-col border-l border-emerald-900/40 bg-[#091a13]">

      {/* Header */}
      <div className="border-b border-emerald-900/40 px-5 py-6">
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center gap-2">
              <Activity size={16} className="text-emerald-300" />
              <h2 className="text-sm font-semibold text-emerald-50">
                Agent Trace
              </h2>
            </div>

            <p className="mt-2 text-[11px] leading-relaxed text-emerald-100/40">
              Live execution insights from the LangGraph workflow.
            </p>
          </div>

          <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-emerald-800/40 bg-[#153326]">
            <Workflow size={17} className="text-amber-300" />
          </div>
        </div>

        <div className="mt-5 flex items-center justify-between rounded-xl border border-emerald-800/35 bg-[#10271d] px-3 py-2.5">
          <span className="text-[10px] font-medium uppercase tracking-wider text-emerald-100/45">
            Execution status
          </span>

          <div className="flex items-center gap-2">
            <span
              className={`h-1.5 w-1.5 rounded-full ${
                isRunning
                  ? 'animate-pulse bg-amber-400'
                  : items.length
                    ? 'bg-lime-400'
                    : 'bg-emerald-900'
              }`}
            />

            <span
              className={`text-[10px] font-semibold ${
                isRunning
                  ? 'text-amber-300'
                  : items.length
                    ? 'text-lime-300'
                    : 'text-emerald-100/40'
              }`}
            >
              {isRunning ? 'Running' : items.length ? 'Completed' : 'Idle'}
            </span>
          </div>
        </div>
      </div>

      {/* Trace timeline */}
      <div className="flex-1 overflow-y-auto px-5 py-5">
        <div className="mb-5 flex items-center justify-between">
          <h3 className="text-[10px] font-bold uppercase tracking-[0.16em] text-emerald-100/40">
            Workflow execution
          </h3>

          <span className="rounded-md border border-emerald-800/30 bg-emerald-400/6 px-2 py-1 text-[10px] tabular-nums text-emerald-100/60">
            {items.length} events
          </span>
        </div>

        {!items.length && !isRunning ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-emerald-800/35 bg-[#10271d]">
              <Search size={22} className="text-emerald-100/30" />
            </div>

            <p className="mt-4 text-xs font-medium text-emerald-50/70">
              No execution yet
            </p>

            <p className="mt-2 max-w-47.5 text-[10px] leading-relaxed text-emerald-100/35">
              Ask an HR question to see how the agent processes your request.
            </p>
          </div>
        ) : (
          <div className="relative space-y-3">
            {items.map((step, index) => {
              const style = getStepStyle(step)
              const Icon = style.icon

              return (
                <div key={`${index}-${step}`} className="relative flex gap-3">
                  <div className="relative flex flex-col items-center">
                    <div
                      className={`relative z-10 flex h-8 w-8 shrink-0 items-center justify-center rounded-xl border ${style.border} ${style.background}`}
                    >
                      <Icon size={14} className={style.color} />
                    </div>

                    {index !== items.length - 1 && (
                      <div className="absolute top-9 h-[calc(100%+12px)] w-px bg-linear-to-b from-emerald-800/60 to-emerald-950/10" />
                    )}
                  </div>

                  <div className="min-w-0 flex-1 rounded-xl border border-emerald-900/35 bg-[#10231a]/80 p-3 transition-colors hover:border-emerald-700/50 hover:bg-[#142d20]">
                    <div className="mb-1 flex items-center justify-between gap-2">
                      <span className="text-[9px] font-bold uppercase tracking-wider text-emerald-100/35">
                        Step {String(index + 1).padStart(2, '0')}
                      </span>

                      <CheckCircle2
                        size={12}
                        className="shrink-0 text-lime-400/70"
                      />
                    </div>

                    <p className="wrap-break-word text-[11px] leading-relaxed text-emerald-50/75">
                      {step}
                    </p>
                  </div>
                </div>
              )
            })}

            {isRunning && (
              <div className="flex items-center gap-3 pl-2 pt-2">
                <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-amber-400/10">
                  <Zap size={13} className="animate-pulse text-amber-300" />
                </div>

                <span className="text-[11px] text-amber-300">
                  Processing workflow...
                </span>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Final source */}
      <div className="border-t border-emerald-900/40 p-5">
        <div className="rounded-2xl border border-emerald-400/15 bg-linear-to-br from-emerald-400/9 via-[#10271d] to-amber-400/4 p-4">
          <div className="flex items-center gap-2">
            <Sparkles size={13} className="text-amber-300" />

            <span className="text-[10px] font-bold uppercase tracking-[0.15em] text-emerald-100/55">
              Final Source
            </span>
          </div>

          <p className="mt-3 wrap-break-word text-sm font-semibold text-emerald-300">
            {sourceUsed || '—'}
          </p>

          <p className="mt-1 text-[10px] text-emerald-100/40">
            Information source used for this response.
          </p>
        </div>
      </div>
    </aside>
  )
}

export default AgentTrace
