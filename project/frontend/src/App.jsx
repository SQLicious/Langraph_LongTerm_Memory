import React, { useEffect, useRef, useState } from 'react'
import * as api from './api.js'

export default function App() {
  const [user, setUser] = useState('sara')
  const [threads, setThreads] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [messages, setMessages] = useState([])
  const [view, setView] = useState('chat')       // 'chat' | 'memory'
  const [memories, setMemories] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const scroller = useRef(null)

  // load threads whenever the user changes
  useEffect(() => { refreshThreads(); setActiveId(null); setMessages([]); setView('chat') }, [user])
  useEffect(() => { if (scroller.current) scroller.current.scrollTop = scroller.current.scrollHeight }, [messages, busy])

  async function refreshThreads() {
    try { setThreads(await api.listThreads(user)) } catch (e) { setError(String(e.message)) }
  }
  async function refreshMemories() {
    try { setMemories(await api.listMemories(user)) } catch (e) { setError(String(e.message)) }
  }

  async function handleNew() {
    const t = await api.newThread(user)
    await refreshThreads()
    setActiveId(t.id); setMessages([]); setView('chat')
  }
  async function openThread(id) {
    setActiveId(id); setView('chat')
    setMessages(await api.getMessages(user, id))
  }
  async function handleSend(e) {
    e?.preventDefault()
    const text = input.trim()
    if (!text || busy) return
    setError('')
    let tid = activeId
    if (!tid) { const t = await api.newThread(user); tid = t.id; setActiveId(tid); await refreshThreads() }
    setInput('')
    setMessages(m => [...m, { role: 'user', content: text }])
    setBusy(true)
    try {
      const { reply } = await api.sendChat(user, tid, text)
      setMessages(m => [...m, { role: 'assistant', content: reply }])
      refreshThreads()
      if (view === 'memory') refreshMemories()
    } catch (e) {
      setError(String(e.message))
      setMessages(m => [...m, { role: 'assistant', content: '⚠️ ' + e.message }])
    } finally { setBusy(false) }
  }
  async function openDashboard() { setView('memory'); await refreshMemories() }
  async function delMemory(key) { await api.deleteMemory(user, key); refreshMemories() }
  async function delThread(id, e) {
    e.stopPropagation()
    await api.deleteThread(user, id); if (activeId === id) { setActiveId(null); setMessages([]) }
    refreshThreads()
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <button className="newchat" onClick={handleNew}>+ New chat</button>

        <div className="userbox">
          <label>User</label>
          <input value={user} onChange={e => setUser(e.target.value)} spellCheck={false}
                 title="Change the user to show that memory is separate per person" />
          <div className="hint">memory is separate per user</div>
        </div>

        <div className="threads">
          {threads.length === 0 && <div className="empty">No conversations yet</div>}
          {threads.map(t => (
            <div key={t.id}
                 className={'thread' + (t.id === activeId && view === 'chat' ? ' active' : '')}
                 onClick={() => openThread(t.id)}>
              <span className="ttitle">{t.title || 'New chat'}</span>
              <button className="del" onClick={(e) => delThread(t.id, e)} title="Delete conversation">×</button>
            </div>
          ))}
        </div>

        <button className={'dashbtn' + (view === 'memory' ? ' active' : '')} onClick={openDashboard}>
          🗄️ Memory dashboard
        </button>
      </aside>

      <main className="main">
        <header className="topbar">
          <div className="brand">Long-term Memory <span>· LangGraph Stores</span></div>
          <div className="who">{view === 'memory' ? 'Memory store for' : 'Chatting as'} <b>{user}</b></div>
        </header>

        {error && <div className="errbar" onClick={() => setError('')}>{error}</div>}

        {view === 'chat' ? (
          <>
            <div className="messages" ref={scroller}>
              {messages.length === 0 && (
                <div className="welcome">
                  <div className="welcomemark">✦</div>
                  <h1>What can I remember for you?</h1>
                  <p>Tell me your name, a preference, or an allergy. Open a new chat and I will still
                     know, because it lives in long-term memory, not in this conversation.</p>
                </div>
              )}
              {messages.map((m, i) => (
                <div key={i} className={'row ' + m.role}>
                  {m.role === 'assistant' && <div className="aiav">✦</div>}
                  <div className="content">{m.content}</div>
                </div>
              ))}
              {busy && (
                <div className="row assistant">
                  <div className="aiav">✦</div>
                  <div className="content"><span className="dots"><i></i><i></i><i></i></span></div>
                </div>
              )}
            </div>
            <div className="composer">
              <form className="inputwrap" onSubmit={handleSend}>
                <input value={input} onChange={e => setInput(e.target.value)}
                       placeholder="Message the assistant…" autoFocus />
                <button className="sendbtn" disabled={busy || !input.trim()} aria-label="Send">↑</button>
              </form>
              <div className="composerhint">Long-term memory persists across all your chats. Open a new chat and ask what it remembers.</div>
            </div>
          </>
        ) : (
          <div className="dashboard">
            <div className="dashhead">
              <div>
                <h2>Long-term memory store</h2>
                <p>Everything the assistant has saved about <b>{user}</b>. These persist across every
                   conversation. Delete any of them and the assistant forgets it.</p>
              </div>
              <button className="refresh" onClick={refreshMemories}>Refresh</button>
            </div>
            <div className="memtable">
              <div className="memrow head">
                <span>Fact</span><span>Saved</span><span></span>
              </div>
              {memories.length === 0 && <div className="empty pad">No memories yet. Chat first.</div>}
              {memories.map(m => (
                <div key={m.key} className="memrow">
                  <span className="fact">{m.fact}</span>
                  <span className="when">{(m.created_at || '').slice(0, 10)}</span>
                  <button className="del" onClick={() => delMemory(m.key)} title="Delete memory">Delete</button>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
