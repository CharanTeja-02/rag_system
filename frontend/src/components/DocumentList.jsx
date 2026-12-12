import React from 'react';
import { BookOpen, FileText, Trash2 } from 'lucide-react';

export default function DocumentList({ documents, selected, setSelected, onDelete }) {
  const toggle = id => setSelected(current => current.includes(id)
    ? current.filter(item => item !== id)
    : [...current, id]);

  return <div className="doc-list">{documents.length ? documents.map(doc => <div className="doc-row" key={doc.document_id}>
    <label className="doc-select">
      <input type="checkbox" checked={selected.includes(doc.document_id)} onChange={() => toggle(doc.document_id)}/>
      <FileText size={16}/><span className="doc-name" title={doc.filename}>{doc.filename}</span>
    </label>
    <button className="delete-button" onClick={() => onDelete(doc)} aria-label={`Delete ${doc.filename}`}><Trash2 size={15}/></button>
  </div>) : <div className="empty-library"><BookOpen size={19}/><span>No documents yet</span><small>Upload a file to get started</small></div>}</div>;
}
