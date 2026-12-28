import { useEffect, useState } from 'react';
import { csrfHeaders } from '../csrf.js';

const initialForm = {
  name: '',
  tagline: '',
  logo_url: '',
  primary_color: '#090909',
  secondary_color: '#e50914',
  footer_text: '',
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

function BrandPage({ brand, onBrandUpdated }) {
  const [form, setForm] = useState(initialForm);
  const [loadError, setLoadError] = useState('');
  const [saveState, setSaveState] = useState('idle');

  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/v1/brand', { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`Could not load brand (${response.status})`);
        return response.json();
      })
      .then((settings) => setForm((current) => ({ ...current, ...settings })))
      .catch((error) => {
        if (error.name !== 'AbortError') setLoadError(error.message);
      });
    return () => controller.abort();
  }, []);

  function updateField(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaveState('saving');
    setLoadError('');

    try {
      const response = await fetch('/api/v1/brand', {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'X-Admin': 'true',
          ...csrfHeaders(),
        },
        body: JSON.stringify({
          ...form,
          logo_url: form.logo_url.trim() || null,
          footer_text: form.footer_text.trim() || null,
        }),
      });
      const result = await readResponse(response);
      if (!response.ok) throw new Error(errorMessage(result, `Save failed (${response.status})`));
      onBrandUpdated({ ...brand, ...result.brand });
      setSaveState('saved');
    } catch (error) {
      setLoadError(error.message || 'Could not save brand settings.');
      setSaveState('idle');
    }
  }

  return (
    <main className="management-page">
      <div className="management-heading">
        <div>
          <p className="eyebrow">SITE CONFIGURATION</p>
          <h1>Brand settings</h1>
          <p>Set the name, logo, and colors used across the viewing experience.</p>
        </div>
      </div>

      <div className="management-grid">
        <form className="management-form" onSubmit={handleSubmit}>
          <label>
            Website title
            <input name="name" maxLength="100" required value={form.name} onChange={updateField} />
          </label>
          <label>
            Tagline
            <input name="tagline" maxLength="200" value={form.tagline} onChange={updateField} />
          </label>
          <label>
            Logo image URL
            <input name="logo_url" type="url" placeholder="https://example.com/logo.png" value={form.logo_url || ''} onChange={updateField} />
          </label>
          <label>
            Footer text
            <input name="footer_text" maxLength="200" value={form.footer_text || ''} onChange={updateField} />
          </label>
          <div className="color-fields">
            <label>
              Background
              <span className="color-input-wrap">
                <input name="primary_color" type="color" value={form.primary_color || '#090909'} onChange={updateField} />
                <span>{form.primary_color}</span>
              </span>
            </label>
            <label>
              Accent
              <span className="color-input-wrap">
                <input name="secondary_color" type="color" value={form.secondary_color || '#e50914'} onChange={updateField} />
                <span>{form.secondary_color}</span>
              </span>
            </label>
          </div>
          {loadError && <p className="form-error" role="alert">{loadError}</p>}
          <div className="form-submit-row">
            <button className="watch-button" type="submit" disabled={saveState === 'saving'}>
              {saveState === 'saving' ? 'Saving…' : 'Save brand'}
            </button>
            {saveState === 'saved' && <span className="success-message" role="status">Brand updated</span>}
          </div>
        </form>

        <aside className="brand-preview" style={{ '--preview-accent': form.secondary_color, backgroundColor: form.primary_color }}>
          <p className="eyebrow">LIVE PREVIEW</p>
          <div className="preview-logo">
            {form.logo_url ? <img src={form.logo_url} alt="Brand logo preview" /> : <span>{form.name.slice(0, 1).toUpperCase() || 'B'}</span>}
          </div>
          <h2>{form.name || 'Website title'}</h2>
          <p>{form.tagline || 'Your tagline will appear here.'}</p>
        </aside>
      </div>
    </main>
  );
}

export default BrandPage;