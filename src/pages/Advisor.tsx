import { useState, useRef, useEffect } from 'react';
import type { FormEvent } from 'react';
import { Bot, SendHorizonal, Sparkles } from 'lucide-react';
import { advisorApi } from '../api/client';
import styles from './Advisor.module.css';

interface Message {
  role: 'user' | 'assistant';
  text: string;
}

const STARTERS = [
  'How can I reduce my transport footprint?',
  'What\'s the biggest change I can make to my diet?',
  'Is solar worth it for my home?',
  'How do my emissions compare to average?',
];

export default function Advisor() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const send = async (question: string) => {
    if (!question.trim() || loading) return;
    setMessages(m => [...m, { role: 'user', text: question }]);
    setInput('');
    setLoading(true);
    try {
      const { data } = await advisorApi.tips(question);
      setMessages(m => [...m, { role: 'assistant', text: data.answer }]);
    } catch {
      setMessages(m => [...m, { role: 'assistant', text: 'Sorry, something went wrong. Please try again.' }]);
    } finally {
      setLoading(false);
    }
  };

  const submit = (e: FormEvent) => { e.preventDefault(); send(input); };

  return (
    <div className="page-wrapper" style={{ display: 'flex', flexDirection: 'column', height: 'calc(100dvh - 2rem)' }}>
      <div className={styles.header}>
        <div>
          <p className="section-label">AI Advisor</p>
          <h2 className={styles.title}>Sustainability advisor</h2>
        </div>
        <span className="tag tag-green"><Sparkles size={11} /> Powered by Claude</span>
      </div>

      <div className={styles.chatArea}>
        {messages.length === 0 && (
          <div className={styles.emptyState}>
            <Bot size={40} style={{ color: 'var(--leaf)' }} />
            <p className={styles.emptyTitle}>Ask about your carbon footprint</p>
            <p className={styles.emptySub}>Claude reads your real emission data and gives personalized advice.</p>
            <div className={styles.starters}>
              {STARTERS.map(s => (
                <button key={s} className={styles.starter} onClick={() => send(s)}>{s}</button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`${styles.msg} ${m.role === 'user' ? styles.userMsg : styles.assistantMsg}`}>
            {m.role === 'assistant' && <Bot size={16} className={styles.botIcon} />}
            <div className={styles.bubble}>{m.text}</div>
          </div>
        ))}

        {loading && (
          <div className={`${styles.msg} ${styles.assistantMsg}`}>
            <Bot size={16} className={styles.botIcon} />
            <div className={styles.thinking}>
              <span /><span /><span />
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={submit} className={styles.inputBar}>
        <input
          type="text"
          placeholder="Ask a sustainability question…"
          value={input}
          onChange={e => setInput(e.target.value)}
          disabled={loading}
          style={{ borderRadius: '10px' }}
        />
        <button className="btn btn-primary" type="submit" disabled={loading || !input.trim()}>
          <SendHorizonal size={15} />
        </button>
      </form>
    </div>
  );
}
