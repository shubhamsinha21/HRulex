
import { useState } from 'react'
import { X } from 'lucide-react'

import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'
import AgentTrace from './components/AgentTrace'
import UploadModal from './components/UploadModal'

import {
  sendChatMessage,
  uploadHRDocument,
} from './services/api'

/** Connects HRULEX interface components with backend APIs.
 * Manages chat, mobile navigation drawers, and document uploads.
 */
function App() {
  const [messages, setMessages] = useState([])
  const [trace, setTrace] = useState([])
  const [sourceUsed, setSourceUsed] = useState('—')

  const [isLoading, setIsLoading] = useState(false)

  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('')

  const [activeMobilePanel, setActiveMobilePanel] = useState(null)

  // Send a question to the HRULEX backend.
  const handleSend = async (question) => {
    if (!question.trim() || isLoading) return

    setMessages((previous) => [
      ...previous,
      {
        id: crypto.randomUUID(),
        role: 'user',
        content: question,
      },
    ])

    setIsLoading(true)
    setTrace(['Running LangGraph workflow...'])
    setSourceUsed('Running')

    try {
      const data = await sendChatMessage(question)

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          content: data.answer || 'No answer was returned.',
          source: data.source_used,
          citations: data.citations || [],
        },
      ])

      setTrace(data.trace || [])
      setSourceUsed(data.source_used || '—')
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          content: `Something went wrong: ${error.message}`,
        },
      ])

      setTrace(['Request failed'])
      setSourceUsed('Error')
    } finally {
      setIsLoading(false)
    }
  }

  // Upload and index an HR knowledge document.
  const handleUpload = async (file, adminKey) => {
    if (isUploading) return

    setIsUploading(true)
    setUploadStatus('Indexing document...')

    try {
      const data = await uploadHRDocument(file, adminKey)

      setUploadStatus(
        `Indexed ${data.file}: ${data.chunks} chunks.`
      )
    } catch (error) {
      setUploadStatus(`Error: ${error.message}`)
    } finally {
      setIsUploading(false)
    }
  }

  const handleOpenUpload = () => {
    setUploadStatus('')
    setIsUploadOpen(true)
    setActiveMobilePanel(null)
  }

  const handleCloseUpload = () => {
    if (isUploading) return
    setIsUploadOpen(false)
  }

  const closeMobilePanel = () => {
    setActiveMobilePanel(null)
  }

  return (
    <div className="flex h-screen min-h-150 w-full overflow-hidden bg-[#071510]">

      {/* Desktop sidebar */}
      <div className="hidden h-full shrink-0 min-[761px]:flex">
        <Sidebar onOpenUpload={handleOpenUpload} />
      </div>

      {/* Main chat interface */}
      <ChatWindow
        messages={messages}
        onSend={handleSend}
        isLoading={isLoading}
        onOpenSidebar={() => setActiveMobilePanel('sidebar')}
        onOpenTrace={() => setActiveMobilePanel('trace')}
      />

      {/* Desktop agent trace */}
      <div className="hidden h-full shrink-0 min-[1051px]:flex">
        <AgentTrace
          items={trace}
          sourceUsed={sourceUsed}
          isRunning={isLoading}
        />
      </div>

      {/* Mobile drawer backdrop */}
      {activeMobilePanel && (
        <div
          className="fixed inset-0 z-40 bg-black/65 backdrop-blur-sm min-[1051px]:hidden"
          onClick={closeMobilePanel}
          aria-hidden="true"
        />
      )}

      {/* Mobile sidebar drawer */}
      {activeMobilePanel === 'sidebar' && (
        <div className="fixed inset-y-0 left-0 z-50 flex w-[min(88vw,300px)] animate-fade-up flex-col bg-[#091a13] shadow-2xl shadow-black/60 min-[761px]:hidden">
          <button
            type="button"
            onClick={closeMobilePanel}
            className="absolute right-3 top-3 z-50 flex h-9 w-9 items-center justify-center rounded-xl border border-emerald-400/20 bg-[#10271d] text-emerald-200 transition hover:bg-emerald-400/15"
            aria-label="Close navigation menu"
          >
            <X size={18} />
          </button>

          <Sidebar onOpenUpload={handleOpenUpload} />
        </div>
      )}

      {/* Mobile agent trace drawer */}
      {activeMobilePanel === 'trace' && (
        <div className="fixed inset-y-0 right-0 z-50 flex w-[min(92vw,360px)] flex-col bg-[#091a13] shadow-2xl shadow-black/60 animate-fade-up min-[1051px]:hidden">
          <button
            type="button"
            onClick={closeMobilePanel}
            className="absolute right-3 top-3 z-50 flex h-9 w-9 items-center justify-center rounded-xl border border-amber-400/20 bg-[#211f15] text-amber-200 transition hover:bg-amber-400/15"
            aria-label="Close agent trace"
          >
            <X size={18} />
          </button>

          <AgentTrace
            items={trace}
            sourceUsed={sourceUsed}
            isRunning={isLoading}
          />
        </div>
      )}

      {/* Document upload modal */}
      <UploadModal
        isOpen={isUploadOpen}
        onClose={handleCloseUpload}
        onUpload={handleUpload}
        isUploading={isUploading}
        uploadStatus={uploadStatus}
      />

    </div>
  )
}

export default App
