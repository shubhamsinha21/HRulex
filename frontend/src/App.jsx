
import { useState } from 'react'

import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'
import AgentTrace from './components/AgentTrace'
import UploadModal from './components/UploadModal'

import {
  sendChatMessage,
  uploadHRDocument,
} from './services/api'

/** Connects HRULEX interface components with backend APIs.
 * Manages chat, agent trace, and document upload states.
 */
function App() {
  const [messages, setMessages] = useState([])
  const [trace, setTrace] = useState([])
  const [sourceUsed, setSourceUsed] = useState('—')

  const [isLoading, setIsLoading] = useState(false)

  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('')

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
  }

  const handleCloseUpload = () => {
    if (isUploading) return
    setIsUploadOpen(false)
  }

  return (
    <div className="flex h-screen min-h-150 w-full overflow-hidden bg-[#071510]">

      {/* Left sidebar */}
      <div className="hidden h-full shrink-0 min-[761px]:flex">
        <Sidebar onOpenUpload={handleOpenUpload} />
      </div>

      {/* Main chat interface */}
      <ChatWindow
        messages={messages}
        onSend={handleSend}
        isLoading={isLoading}
      />

      {/* Right agent trace panel */}
      <div className="hidden h-full shrink-0 min-[1051px]:flex">
        <AgentTrace
          items={trace}
          sourceUsed={sourceUsed}
          isRunning={isLoading}
        />
      </div>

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
