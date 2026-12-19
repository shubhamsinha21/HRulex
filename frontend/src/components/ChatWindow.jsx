
import { useEffect, useRef } from 'react'
import {
  Activity,
  Bot,
  ShieldCheck,
  Sparkles,
  Zap,
  Menu,
} from 'lucide-react'

import ChatMessage from './ChatMessage'
import ChatInput from './ChatInput'

/** Displays the HRULEX conversation and welcome screen.
 * Provides mobile controls for accessing the hidden side panels.
 */
function ChatWindow({
  messages,
  onSend,
  isLoading,
  onOpenSidebar,
  onOpenTrace,
}) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  return (
    <main className="flex min-w-0 flex-1 flex-col bg-[#0b1b13]">

      {/* Top navigation */}
      <header className="flex h-19 shrink-0 items-center justify-between gap-2 border-b border-emerald-900/40 bg-[#0d2017]/90 px-3 backdrop-blur-xl sm:px-5 md:px-8">

        <div className="flex min-w-0 items-center gap-2 sm:gap-3">

          {/* Mobile sidebar button */}
          <button
            type="button"
            onClick={onOpenSidebar}
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-emerald-400/15 bg-emerald-400/[0.06] text-emerald-300 transition hover:bg-emerald-400/15 min-[761px]:hidden"
            aria-label="Open navigation menu"
          >
            <Menu size={19} />
          </button>

          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <h1 className="truncate text-sm font-semibold tracking-wide text-emerald-50 md:text-base">
                Employee Knowledge Copilot
              </h1>
              <span className="hidden rounded-md border border-emerald-400/20 bg-emerald-400/8 px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wider text-emerald-300 sm:inline-flex">
                HRULEX
              </span>
            </div>
            <p className="mt-1 hidden text-xs text-emerald-100/40 sm:block">
              Your intelligent workplace knowledge assistant
            </p>
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-2 sm:gap-3">

          <div className="hidden items-center gap-2 rounded-full border border-lime-400/15 bg-lime-400/6 px-3 py-1.5 sm:flex">
            <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-lime-400" />
            <span className="text-[11px] font-medium text-lime-300">
              System Online
            </span>
          </div>

          <div className="flex items-center gap-1.5 rounded-full border border-amber-400/20 bg-amber-400/[0.07] px-2.5 py-1.5 sm:px-3">
            <Zap size={12} className="text-amber-300" />
            <span className="text-[10px] font-medium text-amber-200 sm:text-[11px]">
              Agentic RAG
            </span>
          </div>

          {/* Mobile agent trace button */}
          <button
            type="button"
            onClick={onOpenTrace}
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-amber-400/20 bg-amber-400/[0.07] text-amber-300 transition hover:bg-amber-400/15 min-[1051px]:hidden"
            aria-label="Open agent trace"
          >
            <Activity size={18} />
          </button>
        </div>
      </header>

      {/* Conversation area */}
      <section className="flex min-h-0 flex-1 flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto px-4 py-8 md:px-8">

          {messages.length === 0 ? (
            <div className="mx-auto flex min-h-full max-w-3xl flex-col items-center justify-center py-10 text-center">

              <div className="relative mb-7">
                <div className="absolute inset-0 rounded-3xl bg-emerald-400/20 blur-2xl" />
                <div className="relative flex h-20 w-20 items-center justify-center rounded-3xl border border-emerald-300/20 bg-linear-to-br from-emerald-400/20 via-teal-500/15 to-amber-400/15 shadow-2xl shadow-emerald-950/40">
                  <Bot size={38} className="text-emerald-300" />
                  <div className="absolute -right-2 -top-2 flex h-7 w-7 items-center justify-center rounded-xl border border-emerald-700/40 bg-[#173326]">
                    <Sparkles size={14} className="text-amber-300" />
                  </div>
                </div>
              </div>

              <div className="mb-3 flex items-center gap-2 rounded-full border border-emerald-400/15 bg-emerald-400/6 px-3 py-1.5">
                <ShieldCheck size={13} className="text-emerald-300" />
                <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-200">
                  Private Knowledge First
                </span>
              </div>

              <h2 className="max-w-xl text-3xl font-semibold tracking-tight text-emerald-50 md:text-4xl">
                How can I help with your
                <span className="block bg-linear-to-r from-emerald-300 via-teal-200 to-amber-300 bg-clip-text text-transparent">
                  workplace questions?
                </span>
              </h2>

              <p className="mt-4 max-w-lg text-sm leading-7 text-emerald-100/50">
                Ask about HR policies, employee benefits, leave rules, or workplace procedures.
                I'll search your company's knowledge base first.
              </p>

              <div className="mt-9 grid w-full max-w-2xl gap-3 text-left sm:grid-cols-2">
                <div className="rounded-2xl border border-emerald-900/40 bg-[#10271d]/75 p-4 transition hover:border-emerald-400/25 hover:bg-emerald-400/4">
                  <div className="mb-3 flex h-8 w-8 items-center justify-center rounded-xl bg-emerald-400/10">
                    <Activity size={16} className="text-emerald-300" />
                  </div>
                  <p className="text-sm font-medium text-emerald-50">
                    Policy intelligence
                  </p>
                  <p className="mt-1 text-xs leading-5 text-emerald-100/45">
                    Get answers grounded in your internal HR documents.
                  </p>
                </div>

                <div className="rounded-2xl border border-amber-900/30 bg-[#211f15]/50 p-4 transition hover:border-amber-400/25 hover:bg-amber-400/4">
                  <div className="mb-3 flex h-8 w-8 items-center justify-center rounded-xl bg-amber-400/10">
                    <Zap size={16} className="text-amber-300" />
                  </div>
                  <p className="text-sm font-medium text-amber-50">
                    Agentic reasoning
                  </p>
                  <p className="mt-1 text-xs leading-5 text-emerald-100/45">
                    Intelligent retrieval, evidence checks, and web fallback.
                  </p>
                </div>
              </div>

              <p className="mt-8 text-[11px] font-medium uppercase tracking-[0.16em] text-emerald-100/30">
                Start with a question below
              </p>
            </div>
          ) : (
            <div className="mx-auto flex max-w-3xl flex-col gap-7 pb-6">
              {messages.map((message, index) => (
                <ChatMessage key={message.id || index} message={message} />
              ))}

              {isLoading && (
                <div className="flex items-start gap-3">
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-emerald-400/15 bg-emerald-400/8">
                    <Bot size={18} className="text-emerald-300" />
                  </div>

                  <div className="rounded-2xl rounded-tl-md border border-emerald-900/40 bg-[#10271d] px-5 py-4">
                    <p className="mb-2 text-xs font-medium text-emerald-50/80">
                      HRULEX is thinking...
                    </p>
                    <div className="flex items-center gap-1.5">
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-emerald-400 [animation-delay:-0.3s]" />
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-teal-300 [animation-delay:-0.15s]" />
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-amber-300" />
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Message composer */}
        <div className="shrink-0 border-t border-emerald-900/40 bg-[#0d2017]/90 px-4 pb-4 pt-4 md:px-8">
          <div className="mx-auto max-w-3xl">
            <ChatInput onSend={onSend} isLoading={isLoading} />
          </div>
        </div>
      </section>
    </main>
  )
}

export default ChatWindow
