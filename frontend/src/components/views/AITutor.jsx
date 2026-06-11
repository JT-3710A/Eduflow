import React, { useState, useRef, useEffect } from 'react';
import { Send, User, Bot, Sparkles } from 'lucide-react';
import { api } from '../../services/api';
import './Views.css';

const AITutor = ({ notebookId }) => {
  const [messages, setMessages] = useState([
    { role: 'ai', content: "Hello! I'm your EduFlow AI Tutor. How can I help you study today?" }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Reset chat when switching notebooks
  useEffect(() => {
    setMessages([
      { role: 'ai', content: "Hello! I'm your EduFlow AI Tutor. How can I help you study today?" }
    ]);
    setInput('');
  }, [notebookId]);

  const handleSend = async (e) => {
    e?.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await api.chat(userMessage.content, notebookId); // ← pass notebookId
      setMessages(prev => [...prev, { role: 'ai', content: response.response }]);
    } catch (error) {
      const errMsg = error?.message || "I'm sorry, I encountered an error connecting to the knowledge base.";
      setMessages(prev => [...prev, { role: 'ai', content: errMsg, isError: true }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="view-container animate-fade-in" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div className="glass-panel chat-container" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden', padding: 0 }}>

        <div className="chat-messages" style={{ flex: 1, overflowY: 'auto', padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`message-wrapper ${msg.role === 'user' ? 'message-user' : 'message-ai'}`}
              style={{ display: 'flex', gap: '1rem', flexDirection: msg.role === 'user' ? 'row-reverse' : 'row' }}
            >
              <div
                className="avatar"
                style={{
                  background: msg.role === 'user' ? 'var(--bg-surface)' : 'var(--gradient-primary)',
                  border: msg.role === 'user' ? '1px solid var(--border-light)' : 'none',
                  flexShrink: 0
                }}
              >
                {msg.role === 'user' ? <User size={20} /> : <Bot size={20} />}
              </div>
              <div
                className="message-bubble"
                style={{
                  background: msg.role === 'user' ? 'var(--primary)' : 'var(--bg-surface)',
                  color: msg.role === 'user' ? 'white' : 'var(--text-main)',
                  padding: '1rem 1.25rem',
                  borderRadius: '16px',
                  borderTopRightRadius: msg.role === 'user' ? 0 : '16px',
                  borderTopLeftRadius: msg.role === 'ai' ? 0 : '16px',
                  maxWidth: '80%',
                  border: msg.role === 'ai' ? '1px solid var(--border-light)' : 'none'
                }}
              >
                {msg.isError ? <span className="text-error">{msg.content}</span> : msg.content}
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="message-wrapper message-ai" style={{ display: 'flex', gap: '1rem' }}>
              <div className="avatar" style={{ background: 'var(--gradient-primary)' }}>
                <Sparkles size={20} />
              </div>
              <div className="message-bubble" style={{ background: 'var(--bg-surface)', padding: '1rem', borderRadius: '16px', borderTopLeftRadius: 0, border: '1px solid var(--border-light)' }}>
                <span className="typing-indicator">Thinking...</span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input-area" style={{ padding: '1rem', borderTop: '1px solid var(--border-light)', background: 'var(--bg-glass)' }}>
          <form onSubmit={handleSend} style={{ display: 'flex', gap: '0.5rem' }}>
            <input
              type="text"
              className="input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask a question about your sources..."
              style={{ flex: 1, borderRadius: 'var(--radius-full)', paddingLeft: '1.5rem' }}
            />
            <button
              type="submit"
              className="btn btn-primary"
              disabled={isLoading || !input.trim()}
              style={{ borderRadius: '50%', width: '48px', height: '48px', padding: 0 }}
            >
              <Send size={20} />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default AITutor;
