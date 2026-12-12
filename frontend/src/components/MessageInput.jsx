import React, { useRef } from 'react';
import { ArrowUp, Paperclip, CornerDownLeft } from 'lucide-react';

export default function MessageInput({ value, setValue, onSend, disabled, loading, onUploadClick }) {
  const area = useRef(null);
  const submit = () => { if (!disabled && value.trim()) { onSend(value.trim()); setValue(''); if (area.current) area.current.style.height = 'auto'; } };
  return <div className="composer-wrap"><div className="composer"><textarea ref={area} rows="1" value={value} disabled={disabled} placeholder={disabled ? 'Select a document to start asking…' : 'Ask a question about your documents…'} onChange={e => {setValue(e.target.value);e.target.style.height='auto';e.target.style.height=`${Math.min(e.target.scrollHeight, 160)}px`}} onKeyDown={e => {if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();submit()}}}/>
      <div className="composer-actions"><button className="attach-button" onClick={onUploadClick} aria-label="Upload a document"><Paperclip size={17}/></button><span className="input-hint"><CornerDownLeft size={12}/> Enter to send · Shift + Enter for newline</span><button className="send-button" disabled={disabled || loading || !value.trim()} onClick={submit} aria-label="Send message">{loading ? <span className="mini-spinner"/> : <ArrowUp size={18}/>}</button></div></div><div className="disclaimer">DocuMind can make mistakes. Verify important details with the cited sources.</div></div>;
}
