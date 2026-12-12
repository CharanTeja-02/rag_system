import React, { useEffect, useRef, useState } from 'react';
import { PanelLeftOpen, CheckCircle2, AlertCircle } from 'lucide-react';
import Sidebar from './components/Sidebar.jsx';
import ChatWindow from './components/ChatWindow.jsx';
import MessageInput from './components/MessageInput.jsx';
import { listDocuments, uploadDocument, deleteDocument, sendChat, errorMessage } from './services/api.js';

export default function App() {
  const [documents, setDocuments] = useState([]); const [selected, setSelected] = useState([]); const [messages, setMessages] = useState([]);
  const [value, setValue] = useState(''); const [loading, setLoading] = useState(false); const [collapsed, setCollapsed] = useState(false); const [toast, setToast] = useState(null);
  const [sessionId, setSessionId] = useState(() => crypto.randomUUID()); const endRef = useRef(null);
  const refresh = async () => { try { const docs = await listDocuments(); setDocuments(docs); setSelected(current => current.filter(id => docs.some(d => d.document_id === id))); } catch (e) { setToast({type:'error',text:`API unavailable: ${errorMessage(e)}`}); } };
  useEffect(() => { refresh(); }, []); useEffect(() => { endRef.current?.scrollIntoView({behavior:'smooth'}); }, [messages, loading]);
  useEffect(() => { if (!toast) return; const t = setTimeout(() => setToast(null), 4500); return () => clearTimeout(t); }, [toast]);
  const upload = async (file, onProgress) => { try { const info = await uploadDocument(file, event => onProgress(event.total ? Math.round(event.loaded * 100 / event.total) : 0)); await refresh(); setSelected(ids => ids.includes(info.document_id) ? ids : [...ids, info.document_id]); setToast({type:'success',text:`${info.filename} is ready to search`}); } catch(e) { setToast({type:'error',text:errorMessage(e)}); } };
  const remove = async doc => { try { await deleteDocument(doc.document_id); setSelected(ids => ids.filter(id => id !== doc.document_id)); await refresh(); setToast({type:'success',text:`${doc.filename} removed`}); } catch(e) { setToast({type:'error',text:errorMessage(e)}); } };
  const newChat = () => { setMessages([]); setValue(''); setSessionId(crypto.randomUUID()); };
  const ask = async question => { if (!selected.length || loading) return; const prior = messages; const next = [...prior, {role:'user',content:question}]; setMessages(next); setLoading(true);
    try { const response = await sendChat({question,document_ids:selected,session_id:sessionId,history:prior.slice(-8).map(({role,content})=>({role,content}))}); setMessages(items => [...items,{role:'assistant',content:response.answer,sources:response.sources,metadata:response.retrieval_metadata}]); }
    catch(e) { setMessages(items => [...items,{role:'assistant',content:'I could not complete that request.',error:errorMessage(e)}]); } finally { setLoading(false); }
  };
  return <div className="app-shell"><Sidebar documents={documents} selected={selected} setSelected={setSelected} onUpload={upload} onDelete={remove} onNewChat={newChat} collapsed={collapsed} setCollapsed={setCollapsed}/>
    <main className="main-panel">{collapsed && <button className="expand-sidebar" onClick={()=>setCollapsed(false)} aria-label="Open sidebar"><PanelLeftOpen size={18}/></button>}
      <header className="topbar"><div><span className="status-dot"/> Workspace <span className="crumb">/</span> <span className="crumb-current">Document chat</span></div><div className="topbar-right"><span>{selected.length} {selected.length===1?'source':'sources'} selected</span><div className="user-chip">D</div></div></header>
      <ChatWindow messages={messages} loading={loading} hasDocs={selected.length>0} onSuggestion={ask} messagesEndRef={endRef}/>
      <MessageInput value={value} setValue={setValue} onSend={ask} disabled={!selected.length} loading={loading} onUploadClick={()=>document.querySelector('input[type=file]')?.click()}/>
    </main>{toast && <div className={`toast ${toast.type}`}>{toast.type==='success'?<CheckCircle2 size={17}/>:<AlertCircle size={17}/>}<span>{toast.text}</span></div>}
  </div>;
}
