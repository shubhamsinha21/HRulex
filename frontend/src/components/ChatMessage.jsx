
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import {
  Bot,
  UserRound,
  ExternalLink,
  Sparkles,
  BookOpen,
} from 'lucide-react'

function isSafeExternalUrl(value) {
  if (typeof value !== 'string') return false

  try {
    const url = new URL(value)
    return url.protocol === 'http:' || url.protocol === 'https:'
  } catch {
    return false
  }
}

function ChatMessage({ message }) {
  const isUser = message.role === 'user'

  return (
    <div
      className={`flex w-full gap-3 ${
        isUser ? 'justify-end' : 'justify-start'
      }`}
    >
      {/* AI Avatar */}
      {!isUser && (
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-emerald-400/20 bg-linear-to-br from-emerald-400/20 to-amber-400/10 shadow-lg shadow-emerald-950/20">
          <Bot size={19} className="text-emerald-300" />
        </div>
      )}

      {/* Message content */}
      <div
        className={`min-w-0 max-w-[85%] sm:max-w-[80%] ${
          isUser ? 'items-end' : 'items-start'
        } flex flex-col`}
      >
        <div
          className={`mb-1.5 flex items-center gap-2 px-1 ${
            isUser ? 'flex-row-reverse' : ''
          }`}
        >
          <span className="text-[11px] font-semibold text-emerald-50/75">
            {isUser ? 'You' : 'HRULEX Assistant'}
          </span>

          {!isUser && (
            <span className="rounded-full border border-emerald-400/15 bg-emerald-400/[0.07] px-2 py-0.5 text-[9px] font-medium text-emerald-300">
              AI Response
            </span>
          )}
        </div>

        <div
          className={`w-full rounded-2xl border px-4 py-3.5 shadow-lg shadow-black/10 ${
            isUser
              ? 'rounded-tr-sm border-emerald-400/20 bg-linear-to-br from-emerald-500/15 to-amber-500/6 text-emerald-50'
              : 'rounded-tl-sm border-emerald-900/35 bg-[#10231a] text-emerald-50/85'
          }`}
        >
          {isUser ? (
            <p className="whitespace-pre-wrap wrap-break-word text-[13px] leading-7">
              {message.content}
            </p>
          ) : (
            <div className="chat-markdown wrap-break-word text-[13px] leading-7">
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  a: ({ href, children }) =>
                    isSafeExternalUrl(href) ? (
                      <a
                        href={href}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 text-emerald-300 underline decoration-emerald-400/30 underline-offset-4 hover:text-amber-200"
                      >
                        {children}
                        <ExternalLink size={11} />
                      </a>
                    ) : (
                      <span>{children}</span>
                    ),

                  code: ({ children, className }) => (
                    <code
                      className={`${className || ''} rounded-md bg-[#081c14] px-1.5 py-0.5 text-emerald-300`}
                    >
                      {children}
                    </code>
                  ),

                  pre: ({ children }) => (
                    <pre className="my-3 overflow-x-auto rounded-xl border border-emerald-800/30 bg-[#081c14] p-4 text-xs leading-6">
                      {children}
                    </pre>
                  ),

                  table: ({ children }) => (
                    <div className="my-3 overflow-x-auto rounded-lg border border-emerald-800/30">
                      <table className="w-full border-collapse text-left text-xs">
                        {children}
                      </table>
                    </div>
                  ),

                  th: ({ children }) => (
                    <th className="border-b border-emerald-800/40 bg-emerald-400/8 px-3 py-2 font-semibold text-emerald-100">
                      {children}
                    </th>
                  ),

                  td: ({ children }) => (
                    <td className="border-b border-emerald-900/30 px-3 py-2 text-emerald-50/70">
                      {children}
                    </td>
                  ),

                  ul: ({ children }) => (
                    <ul className="my-2 list-disc space-y-1 pl-5">
                      {children}
                    </ul>
                  ),

                  ol: ({ children }) => (
                    <ol className="my-2 list-decimal space-y-1 pl-5">
                      {children}
                    </ol>
                  ),

                  h1: ({ children }) => (
                    <h1 className="mb-2 mt-4 text-lg font-bold text-emerald-50">
                      {children}
                    </h1>
                  ),

                  h2: ({ children }) => (
                    <h2 className="mb-2 mt-4 text-base font-bold text-emerald-50">
                      {children}
                    </h2>
                  ),

                  h3: ({ children }) => (
                    <h3 className="mb-2 mt-3 text-sm font-bold text-emerald-100">
                      {children}
                    </h3>
                  ),

                  blockquote: ({ children }) => (
                    <blockquote className="my-3 rounded-r-lg border-l-2 border-amber-400/60 bg-amber-400/4 pl-4 text-emerald-100/55">
                      {children}
                    </blockquote>
                  ),
                }}
              >
                {message.content}
              </ReactMarkdown>
            </div>
          )}
        </div>

        {/* Source label */}
        {!isUser && message.source && (
          <div className="mt-2 flex items-center gap-2 rounded-lg border border-emerald-400/10 bg-emerald-400/5 px-3 py-2">
            <BookOpen size={12} className="shrink-0 text-emerald-400" />

            <span className="text-[10px] font-medium text-emerald-100/45">
              Source:
            </span>

            <span className="break-all text-[10px] font-semibold text-emerald-300">
              {message.source}
            </span>
          </div>
        )}

        {/* Citations */}
        {!isUser && message.citations?.length > 0 && (
          <div className="mt-3 w-full rounded-xl border border-emerald-900/35 bg-[#10231a]/70 p-3">
            <div className="mb-2 flex items-center gap-2">
              <Sparkles size={12} className="text-amber-300" />
              <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-100/55">
                References & Sources
              </span>
            </div>

            <div className="space-y-2">
              {message.citations.map((citation, index) => (
                <div
                  key={`${citation.url || citation.title}-${index}`}
                  className="flex items-start gap-2"
                >
                  <span className="mt-0.5 text-[10px] text-emerald-100/30">
                    {String(index + 1).padStart(2, '0')}
                  </span>

                  {isSafeExternalUrl(citation.url) ? (
                    <a
                      href={citation.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex min-w-0 items-center gap-1.5 break-all text-[11px] text-emerald-300 transition-colors hover:text-amber-200"
                    >
                      {citation.title || citation.url}
                      <ExternalLink size={11} className="shrink-0" />
                    </a>
                  ) : (
                    <span className="break-all text-[11px] text-emerald-100/55">
                      {citation.title || 'Source'}
                    </span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* User Avatar */}
      {isUser && (
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-amber-400/20 bg-linear-to-br from-amber-400/15 to-emerald-400/10">
          <UserRound size={17} className="text-amber-200" />
        </div>
      )}
    </div>
  )
}

export default ChatMessage
