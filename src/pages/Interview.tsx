import { useState, useRef, useEffect } from 'react';
import type { FormEvent } from 'react';
import { MessageSquare, SendHorizonal, RefreshCw } from 'lucide-react';
import { interviewApi } from '../api/client';
import styles from './Interview.module.css';

interface Message { role: 'user' | 'assistant'; text: string; }

export default function Interview() {
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [done, setDone] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-start interview on mount
  useEffect(() => {
    startInterview();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const startInterview = async () => {
    setMessages([]);
    setSessionId(undefined);
    setDone(false);
    setLoading(true);
    try {
      const { data } = await interviewApi.message({ message: 'hi' });
      setSessionId(data.session_id);
      setMessages([{ role: 'assistant', text: data.reply }]);
      if (data.done) setDone(true);
    } catch {
      setMessages([{ role: 'assistant', text: 'Failed to start. Please try again.' }]);
    } finally {
      setLoading(false);
    }
  };

  const send = async (e: FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading || done) return;
    const userMsg = input.trim();
    setInput('');
    setMessages(m => [...m, { role: 'user', text: userMsg }]);
    setLoading(true);
    try {
      const { data } = await interviewApi.message({ session_id: sessionId, message: userMsg });
      setSessionId(data.session_id);
      setMessages(m => [...m, { role: 'assistant', text: data.reply }]);
      if (data.done) setDone(true);
    } catch {
      setMessages(m => [...m, { role: 'assistant', text: 'Something went wrong. Please try again.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-wrapper" style={{ display: 'flex', flexDirection: 'column', height: 'calc(100dvh - 2rem)' }}>
      <div className={styles.header}>
        <div>
          <p className="section-label">AI Assistant</p>
          <h2 className={styles.title}>Log, ask, or get suggestions</h2>
        </div>
        <button className="btn btn-ghost" onClick={startInterview} disabled={loading}>
          <RefreshCw size={13} /> New session
        </button>
      </div>

      <div className={styles.chatArea}>
        {messages.map((m, i) => (
          <div key={i} className={`${styles.msg} ${m.role === 'user' ? styles.userMsg : styles.botMsg}`}>
            {m.role === 'assistant' && <MessageSquare size={15} className={styles.botIcon} />}
            <div className={styles.bubble}>{m.text}</div>
          </div>
        ))}

        {loading && (
          <div className={`${styles.msg} ${styles.botMsg}`}>
            <MessageSquare size={15} className={styles.botIcon} />
            <div className={styles.thinking}><span /><span /><span /></div>
          </div>
        )}

        {done && (
          <div className={styles.doneBar}>
            ✅ Session complete — activities have been logged!
            <button className="btn btn-ghost" style={{ fontSize: '0.8rem', padding: '0.3rem 0.7rem' }} onClick={startInterview}>
              Start another
            </button>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {!done && (
        <form onSubmit={send} className={styles.inputBar}>
          <input
            type="text"
            placeholder="Reply to the agent…"
            value={input}
            onChange={e => setInput(e.target.value)}
            disabled={loading}
            style={{ borderRadius: '10px' }}
          />
          <button className="btn btn-primary" type="submit" disabled={loading || !input.trim()}>
            <SendHorizonal size={15} />
          </button>
        </form>
      )}
    </div>
  );
}