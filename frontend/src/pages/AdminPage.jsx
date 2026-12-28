import { useEffect, useRef, useState } from 'react';
import { csrfHeaders } from '../csrf.js';

const emptyVideo = {
  title: '',
  description: '',
  genre: '',
  rating: '',
  release_year: '',
  duration_minutes: '',
  stream_url: '',
  thumbnail_url: '',
};

async function readResponse(response) {
  const text = await response.text();
  const isJson = response.headers.get('content-type')?.includes('application/json');

  if (isJson && text) {
    try {
      return JSON.parse(text);
    } catch {
      if (response.ok) throw new Error('The server returned invalid JSON.');
    }
  }

  if (!response.ok) {
    throw new Error(text.trim().slice(0, 240) || `Request failed (${response.status})`);
  }

  return {};
}

function errorMessage(result, fallback) {
  if (Array.isArray(result?.detail)) {
    return result.detail.map((item) => item.msg).filter(Boolean).join(', ') || fallback;
  }
  return result?.detail || result?.error || fallback;
}

function AdminPage() {
  const [form, setForm] = useState(emptyVideo);
  const [titles, setTitles] = useState([]);
  const [loadError, setLoadError] = useState('');
  const [saveState, setSaveState] = useState('idle');
  const [editingId, setEditingId] = useState(null);
  const [uploadFile, setUploadFile] = useState(null);
  const fileInputRef = useRef(null);

  async function loadTitles(signal) {
    try {
      const response = await fetch('/api/v1/catalog', { signal });
      if (!response.ok) throw new Error(`Could not load catalog (${response.status})`);
      setTitles(await response.json());
    } catch (error) {
      if (error.name !== 'AbortError') setLoadError(error.message);
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    loadTitles(controller.signal);
    return () => controller.abort();
  }, []);

  function updateField(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  function editTitle(title) {
    setEditingId(title.id);
    setSaveState('idle');
    setLoadError('');
    setForm({
      title: title.title || '',
      description: title.description || '',
      genre: title.genre || '',
      rating: title.rating || '',
      release_year: title.release_year ? String(title.release_year) : '',
      duration_minutes: title.duration ? String(Math.round(title.duration / 60)) : '',
      stream_url: title.stream_url || '',
      thumbnail_url: title.thumbnail_url || '',
    });
    setUploadFile(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  }

  function cancelEdit() {
    setEditingId(null);
    setSaveState('idle');
    setLoadError('');
    setForm(emptyVideo);
    setUploadFile(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaveState('saving');
    setLoadError('');

    const payload = {
      title: form.title.trim(),
      description: form.description.trim() || null,
      genre: form.genre.trim() || null,
      rating: form.rating || null,
      release_year: form.release_year ? Number(form.release_year) : null,
      duration: form.duration_minutes ? Number(form.duration_minutes) * 60 : null,
      stream_url: form.stream_url.trim(),
      thumbnail_url: form.thumbnail_url.trim() || null,
    };

    try {
      let response;
      if (uploadFile) {
        const body = new FormData();
        body.append('file', uploadFile);
        body.append('title', payload.title);
        if (payload.duration !== null) body.append('duration', String(payload.duration));
        if (payload.description) body.append('description', payload.description);
        if (payload.genre) body.append('genre', payload.genre);
        if (payload.rating) body.append('rating', payload.rating);
        if (payload.release_year) body.append('release_year', String(payload.release_year));
        if (payload.thumbnail_url) body.append('thumbnail_url', payload.thumbnail_url);
        if (editingId) body.append('video_id', editingId);
        response = await fetch('/api/v1/catalog/upload', {
          method: 'POST',
          headers: { 'X-Admin': 'true', ...csrfHeaders() },
          body,
        });
      } else {
        response = await fetch(editingId ? `/api/v1/catalog/${editingId}` : '/api/v1/catalog', {
          method: editingId ? 'PATCH' : 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Admin': 'true',
            ...csrfHeaders(),
          },
          body: JSON.stringify(payload),
        });
      }
      const result = await readResponse(response);
      if (!response.ok) throw new Error(errorMessage(result, `Could not save title (${response.status})`));
      setTitles((current) => editingId
        ? current.map((title) => title.id === editingId ? result : title)
        : [result, ...current]);
      setEditingId(null);
      setForm(emptyVideo);
      setUploadFile(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
      setSaveState('saved');
    } catch (error) {
      setLoadError(error.message || 'Could not publish this title.');
      setSaveState('idle');
    }
  }

  return (
    <main className="management-page">
      <div className="management-heading">
        <div>
          <p className="eyebrow">CONTENT OPERATIONS</p>
          <h1>Video library</h1>
          <p>Publish a catalog title and attach its playable stream URL.</p>
        </div>
        <span className="admin-count">{String(titles.length).padStart(2, '0')} titles</span>
      </div>

      <div className="management-grid admin-grid">
        <form className="management-form" onSubmit={handleSubmit}>
          <h2>{editingId ? 'Edit title' : 'Publish title'}</h2>
          <label>
            Title
            <input name="title" maxLength="200" required value={form.title} onChange={updateField} />
          </label>
          <label>
            HLS / DASH / MP4 URL
            <input name="stream_url" type="url" required={!uploadFile} placeholder="https://media.example.com/master.m3u8" value={form.stream_url} onChange={updateField} />
          </label>
          <label>
            Or upload a video file
            <input
              ref={fileInputRef}
              type="file"
              accept="video/mp4,video/webm,video/quicktime,video/x-matroska"
              onChange={(event) => setUploadFile(event.target.files?.[0] || null)}
            />
          </label>
          <p className="field-note">Choose a stream URL or upload a local video. Uploads are stored in MinIO; the file input takes precedence when selected.</p>
          {uploadFile && <p className="selected-file" role="status">Selected: {uploadFile.name}</p>}
          <label>
            Thumbnail image URL
            <input name="thumbnail_url" type="url" placeholder="https://images.example.com/poster.jpg" value={form.thumbnail_url} onChange={updateField} />
          </label>
          <div className="form-row">
            <label>
              Genre
              <input name="genre" maxLength="100" value={form.genre} onChange={updateField} />
            </label>
            <label>
              Rating
              <select name="rating" value={form.rating} onChange={updateField}>
                <option value="">Not rated</option>
                <option>G</option><option>PG</option><option>PG-13</option><option>R</option><option>TV-MA</option>
              </select>
            </label>
          </div>
          <div className="form-row">
            <label>
              Release year
              <input name="release_year" type="number" min="1900" max="2100" value={form.release_year} onChange={updateField} />
            </label>
            <label>
              Runtime (minutes)
              <input name="duration_minutes" type="number" min="1" value={form.duration_minutes} onChange={updateField} />
            </label>
          </div>
          <label>
            Description
            <textarea name="description" rows="3" value={form.description} onChange={updateField} />
          </label>
          {loadError && <p className="form-error" role="alert">{loadError}</p>}
          <div className="form-submit-row">
            <button className="watch-button" type="submit" disabled={saveState === 'saving'}>
              {saveState === 'saving' ? 'Saving…' : editingId ? 'Save changes' : 'Publish title'}
            </button>
            {editingId && <button className="text-button" type="button" onClick={cancelEdit}>Cancel</button>}
            {saveState === 'saved' && <span className="success-message" role="status">Title published</span>}
          </div>
        </form>

        <section className="admin-library" aria-labelledby="admin-library-heading">
          <div className="admin-list-heading">
            <h2 id="admin-library-heading">Published titles</h2>
            <span>{titles.length}</span>
          </div>
          {titles.length === 0 ? (
            <p className="field-note">No titles yet. Published titles appear in the viewer library.</p>
          ) : (
            <ul className="admin-title-list">
              {titles.map((title) => (
                <li key={title.id}>
                  <span className="admin-title-initial">{title.title.slice(0, 1).toUpperCase()}</span>
                  <span className="admin-title-copy">
                    <strong>{title.title}</strong>
                    <small>{[title.release_year, title.genre].filter(Boolean).join(' · ') || 'No details'}</small>
                  </span>
                  <span className={title.stream_url ? 'stream-status stream-ready' : 'stream-status'}>
                    {title.stream_url ? 'URL added' : 'No stream'}
                  </span>
                  <button className="admin-edit-button" type="button" onClick={() => editTitle(title)}>
                    Edit
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </main>
  );
}

export default AdminPage;