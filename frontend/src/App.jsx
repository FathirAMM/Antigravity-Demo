import { useEffect, useRef, useState } from 'react'

// Set VITE_API_URL in frontend/.env to point at a deployed backend.
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const STORAGE_KEY = 'chat-history'

function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || []
  } catch {
    return []
  }
}

function App() {
  const [messages, setMessages] = useState(loadHistory)
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const bottomRef = useRef(null)

  // Keep the newest message in view and remember the chat across page reloads.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
    localStorage.setItem(STORAGE_KEY, JSON.stringify(messages))
  }, [messages, isLoading])

  const sendMessage = async (e) => {
    e.preventDefault()
    const text = input.trim()
    if (!text || isLoading) return

    const history = messages.filter((m) => !m.error)
    setMessages((prev) => [...prev, { role: 'user', content: text }])
    setInput('')
    setIsLoading(true)

    try {
      // Send the earlier messages too, so the bot remembers the conversation.
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, history }),
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) {
        throw new Error(data.detail || `Server error (${response.status})`)
      }
      setMessages((prev) => [...prev, { role: 'assistant', content: data.reply }])
    } catch (error) {
      const reason = error instanceof TypeError ? `Can't reach the server at ${API_URL}.` : error.message
      setMessages((prev) => [...prev, { role: 'assistant', content: `⚠️ ${reason}`, error: true }])
    } finally {
      setIsLoading(false)
    }
  }

  const clearChat = () => {
    setMessages([])
    localStorage.removeItem(STORAGE_KEY)
  }

  return (
    <div className="container">
      <header>
        <h1>AI Chatbot</h1>
        {messages.length > 0 && (
          <button className="clear-button" onClick={clearChat} disabled={isLoading}>
            New chat
          </button>
        )}
      </header>

      <div className="chat-window">
        {messages.length === 0 && (
          <div className="empty-state">
            <p>Start a conversation with the AI!</p>
          </div>
        )}

        {messages.map((msg, index) => (
          <div key={index} className={`message ${msg.role === 'user' ? 'user' : 'ai'}`}>
            <div className={`message-bubble${msg.error ? ' error' : ''}`}>{msg.content}</div>
          </div>
        ))}

        {isLoading && (
          <div className="message ai">
            <div className="message-bubble typing">
              <span>.</span><span>.</span><span>.</span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={sendMessage} className="input-area">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type a message..."
          disabled={isLoading}
          autoFocus
        />
        <button type="submit" disabled={isLoading || !input.trim()}>
          Send
        </button>
      </form>
    </div>
  )
}

export default App
