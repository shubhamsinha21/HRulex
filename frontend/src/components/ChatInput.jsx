
import { useState } from 'react'
import {
  ArrowUp,
  Sparkles,
  LoaderCircle,
  CornerDownLeft,
  ShieldCheck,
} from 'lucide-react'

const exampleQuestions = [
  'How many annual leave days do employees receive?',
  'What is our remote work policy?',
  'What are the latest public holiday rules in India?',
]

/** Handles HR questions and suggested prompts.
 * Supports Enter to send and Shift+Enter for a new line.
 */
function ChatInput({ onSend, isLoading }) {
  const [question, setQuestion] = useState('')

  const submitQuestion = (value = question) => {
    const trimmed = value.trim()

    if (!trimmed || isLoading) return

    onSend(trimmed)
    setQuestion('')
  }

  const handleSubmit = (event) => {
    event.preventDefault()
    submitQuestion()
  }

  const handleKeyDown = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      submitQuestion()
    }
  }

  return (
    <div className="w-full space-y-4">

      {/* Example prompts */}
      <div className="flex flex-wrap gap-2">
        {exampleQuestions.map((example) => (
          <button
            key={example}
            type="button"
            disabled={isLoading}
            onClick={() => submitQuestion(example)}
            className="group flex items-center gap-2 rounded-full border border-emerald-900/40 bg-[#10271d]/70 px-3.5 py-2 text-left text-[10px] font-medium text-emerald-100/55 transition-all duration-200 hover:border-emerald-400/30 hover:bg-emerald-400/[0.07] hover:text-emerald-200 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Sparkles
              size={11}
              className="shrink-0 text-amber-300/60 transition-colors group-hover:text-amber-300"
            />
            {example}
          </button>
        ))}
      </div>

      {/* Composer */}
      <form
        onSubmit={handleSubmit}
        className="group relative rounded-2xl border border-emerald-800/40 bg-[#10251b] p-2 shadow-2xl shadow-black/20 transition-all duration-200 focus-within:border-emerald-400/40 focus-within:shadow-emerald-950/30"
      >
        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
          rows={2}
          placeholder="Ask anything about HR policies, employee benefits or workplace guidelines..."
          className="max-h-36 min-h-16 w-full resize-none bg-transparent px-3 py-3 text-[13px] leading-6 text-emerald-50 outline-none placeholder:text-emerald-100/30 disabled:opacity-50"
        />

        <div className="flex items-center justify-between gap-3 px-2 pb-1">
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1.5 rounded-lg border border-emerald-400/10 bg-emerald-400/6 px-2 py-1.5">
              <ShieldCheck size={12} className="text-emerald-300" />
              <span className="text-[9px] font-semibold text-emerald-200">
                Private KB First
              </span>
            </div>

            <span className="hidden items-center gap-1 text-[10px] text-emerald-100/30 sm:flex">
              <CornerDownLeft size={11} />
              Enter to send
            </span>
          </div>

          <button
            type="submit"
            disabled={!question.trim() || isLoading}
            className="flex items-center gap-2 rounded-xl bg-linear-to-r from-emerald-400 via-teal-400 to-lime-300 px-4 py-2.5 text-xs font-bold text-[#071510] shadow-lg shadow-emerald-950/40 transition-all duration-200 hover:from-emerald-300 hover:via-teal-300 hover:to-lime-200 hover:shadow-emerald-900/40 disabled:cursor-not-allowed disabled:opacity-40 disabled:shadow-none"
          >
            {isLoading ? (
              <>
                <LoaderCircle size={14} className="animate-spin" />
                Processing
              </>
            ) : (
              <>
                Ask Agent
                <ArrowUp size={15} />
              </>
            )}
          </button>
        </div>
      </form>

      <p className="text-center text-[10px] text-emerald-100/30">
        HRULEX can use internal company policies and external information.
        Always verify important HR decisions with your HR team.
      </p>
    </div>
  )
}

export default ChatInput
