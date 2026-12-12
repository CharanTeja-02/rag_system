import React, { useRef, useState } from 'react';
import { Upload, LoaderCircle } from 'lucide-react';

export default function FileUpload({ onUpload }) {
  const input = useRef(null); const [busy, setBusy] = useState(false); const [progress, setProgress] = useState(0); const [drag, setDrag] = useState(false);
  const handle = async file => { if (!file) return; setBusy(true); setProgress(0); try { await onUpload(file, p => setProgress(p)); } finally { setBusy(false); } };
  return <><input ref={input} type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" hidden onChange={e => { handle(e.target.files?.[0]); e.target.value = ''; }}/>
    <button className={`upload-button ${drag ? 'dragging' : ''}`} disabled={busy} onClick={() => input.current?.click()} onDragOver={e => {e.preventDefault();setDrag(true)}} onDragLeave={() => setDrag(false)} onDrop={e => {e.preventDefault();setDrag(false);handle(e.dataTransfer.files?.[0])}}>
      {busy ? <LoaderCircle className="spin" size={17}/> : <Upload size={17}/>}<span>{busy ? `Processing ${progress}%` : 'Upload documents'}</span></button>
  </>;
}
