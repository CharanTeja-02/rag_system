import React from 'react';
import { Bot, User, FileText } from 'lucide-react';

export default function ChatMessage({ message }) {
  const user = message.role === 'user';
  return <article className={`message ${user ? 'user-message' : 'assistant-message'}`}><div className={`avatar ${user ? 'user-avatar' : 'ai-avatar'}`}>{user ? <User size={16}/> : <Bot size={17}/>}</div><div className="message-body"><div className="message-label">{user ? 'You' : 'DocuMind'}</div><div className="message-text">{message.content}</div>
    {!!message.sources?.length && <div className="sources"><div className="sources-label">SOURCES</div>{message.sources.map((source, index) => <div className="source-card" key={`${source.document_id}-${index}`}><FileText size={15}/><div><strong>{source.filename}</strong><span>{source.page ? `Page ${source.page}` : 'Document'}{source.excerpt ? ` · “${source.excerpt.slice(0, 220)}${source.excerpt.length > 220 ? '…' : ''}”` : ''}</span></div></div>)}</div>}
    {message.error && <div className="inline-error">{message.error}</div>}
  </div></article>;
}
