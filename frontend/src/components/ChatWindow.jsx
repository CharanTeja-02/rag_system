import React from 'react';
import { FileSearch, ShieldCheck, Zap, BookOpenText, Sparkles, LoaderCircle } from 'lucide-react';
import ChatMessage from './ChatMessage.jsx';

const suggestions = ['What are the main findings?', 'Summarize this document', 'What key dates are mentioned?'];
export default function ChatWindow({ messages, loading, hasDocs, onSuggestion, messagesEndRef }) {
  return <div className="chat-scroll"><div className="chat-content">
    {!messages.length ? <div className="welcome"><div className="welcome-icon"><Sparkles size={22}/></div><div className="eyebrow">YOUR DOCUMENTS, UNDERSTOOD</div><h1>Ask anything about<br/><span>your documents.</span></h1><p>Upload PDFs or Word files, then ask questions and get answers grounded in your sources.</p>
      <div className="feature-grid"><div><FileSearch size={18}/><strong>Find answers</strong><span>Search every page in seconds</span></div><div><ShieldCheck size={18}/><strong>Grounded responses</strong><span>Answers with source citations</span></div><div><Zap size={18}/><strong>Research faster</strong><span>Connect insights across files</span></div></div>
      {hasDocs && <div className="suggestions"><div className="suggestion-title"><BookOpenText size={15}/> TRY ASKING</div>{suggestions.map(text => <button key={text} onClick={() => onSuggestion(text)}>{text}<span>→</span></button>)}</div>}
    </div> : <div className="message-list">{messages.map((message, index) => <ChatMessage key={index} message={message}/>)}{loading && <div className="thinking"><div className="avatar ai-avatar"><Sparkles size={16}/></div><div><span>Reading your documents</span><LoaderCircle className="spin" size={16}/></div></div>}<div ref={messagesEndRef}/></div>}
    {!messages.length && <div ref={messagesEndRef}/>}
  </div></div>;
}
