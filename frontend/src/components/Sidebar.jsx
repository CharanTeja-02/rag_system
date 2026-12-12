import React from 'react';
import { MessageSquarePlus, PanelLeftClose, Sparkles } from 'lucide-react';
import FileUpload from './FileUpload.jsx';
import DocumentList from './DocumentList.jsx';

export default function Sidebar({ documents, selected, setSelected, onUpload, onDelete, onNewChat, collapsed, setCollapsed }) {
  return <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
    <div className="brand"><div className="brand-mark"><Sparkles size={18}/></div>{!collapsed && <><strong>DocuMind</strong><button className="icon-button push" onClick={() => setCollapsed(true)} aria-label="Collapse sidebar"><PanelLeftClose size={17}/></button></>}</div>
    {!collapsed && <>
      <button className="new-chat" onClick={onNewChat}><MessageSquarePlus size={17}/>New chat</button>
      <div className="section-head"><span>YOUR LIBRARY</span><span className="count-pill">{documents.length}</span></div>
      <DocumentList documents={documents} selected={selected} setSelected={setSelected} onDelete={onDelete}/>
      <div className="sidebar-bottom"><FileUpload onUpload={onUpload}/><p>PDF and DOCX · Up to 25 MB</p></div>
    </>}
  </aside>;
}
