import { useEffect, useState } from 'react';
import ShakaPlayer from './components/ShakaPlayer.jsx';
import './App.css';

const catalogUrl = '/api/v1/catalog';

function ViewerPage({ brand }) {
  const [titles, setTitles] = useState([]);
  const [query, setQuery] = useState('');
  const [loadState, setLoadState] = useState('loading');
  const [loadError, setLoadError] = useState('');
  const [selectedTitle, setSelectedTitle] = useState(null);

  async function loadCatalog(signal) {
    setLoadState('loading');
    setLoadError('');

    try {
      const response = await fetch(catalogUrl, { signal });
      if (!response.ok) throw new Error(`Catalog request failed (${response.status})`);
      setTitles(await response.json());
      setLoadState('ready');
    } catch (error) {
      if (error.name === 'AbortError') return;
      setLoadError(error.message || 'Could not load the catalog.');
      setLoadState('error');
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    loadCatalog(controller.signal);
    return () => controller.abort();
  }, []);

  const filteredTitles = titles.filter((title) => {
    const searchText = `${title.title} ${title.genre || ''} ${title.description || ''}`.toLowerCase();
    return searchText.includes(query.trim().toLowerCase());
  });
  const featuredTitle = titles[0];

  return (
    <>
      <main className="main-content">
        <section className="intro-band">
          <div className="intro-copy">
            <p className="eyebrow">{brand?.tagline || 'THE STREAMING COLLECTION'}</p>
            <h1>{featuredTitle?.title || 'Your next favorite is waiting.'}</h1>
            <p className="intro-description">
              {featuredTitle?.description || 'Find something worth watching in the collection.'}
            </p>
            {featuredTitle && (
              <button className="watch-button hero-watch" onClick={() => setSelectedTitle(featuredTitle)}>
                <span aria-hidden="true">▶</span> Watch now
              </button>
            )}
          </div>
          <div className="collection-stamp" aria-label={`${titles.length} titles in collection`}>
            <span className="stamp-label">IN THE LIBRARY</span>
            <strong>{String(titles.length).padStart(2, '0')}</strong>
            <span className="stamp-caption">titles</span>
          </div>
          <div className="intro-index" aria-hidden="true">01 / 01</div>
        </section>

        <section className="catalog-section" aria-labelledby="catalog-heading">
          <div className="catalog-heading-row">
            <div>
              <p className="eyebrow">PICK UP SOMETHING GOOD</p>
              <h2 id="catalog-heading">Popular in your library</h2>
            </div>
            <label className="search-box">
              <span className="search-icon" aria-hidden="true">⌕</span>
              <input
                type="search"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Search titles or genres"
                aria-label="Search titles or genres"
              />
            </label>
          </div>

          {loadState === 'loading' && <p className="status-message">Loading your collection…</p>}
          {loadState === 'error' && (
            <div className="status-message status-error" role="alert">
              <span>{loadError}</span>
              <button className="text-button" onClick={() => loadCatalog()} type="button">Retry</button>
            </div>
          )}
          {loadState === 'ready' && filteredTitles.length === 0 && (
            <div className="empty-state">
              <div className="empty-symbol" aria-hidden="true">◫</div>
              <div>
                <h3>{titles.length === 0 ? 'Nothing to watch just yet.' : 'No matches in this collection.'}</h3>
                <p>{titles.length === 0
                  ? 'New titles will appear here when they are published.'
                  : 'Try a different title or genre.'}</p>
              </div>
            </div>
          )}
          {loadState === 'ready' && filteredTitles.length > 0 && (
            <div className="title-grid">
              {filteredTitles.map((title, index) => (
                <article className="title-item" key={title.id}>
                  <button
                    className={`title-art title-art-${index % 4}`}
                    onClick={() => setSelectedTitle(title)}
                    type="button"
                    aria-label={`${title.stream_url ? 'Watch' : 'View'} ${title.title}`}
                  >
                    {title.thumbnail_url && (
                      <img
                        className="title-thumbnail"
                        src={title.thumbnail_url}
                        alt=""
                        loading="lazy"
                        onError={(event) => { event.currentTarget.style.display = 'none'; }}
                      />
                    )}
                    <span className="art-index">NO. {String(index + 1).padStart(2, '0')}</span>
                    <span className="art-glyph" aria-hidden="true">{(title.title || '?').slice(0, 1).toUpperCase()}</span>
                    <span className="art-genre">{title.genre || 'FEATURE'}</span>
                    <span className="watch-overlay"><span aria-hidden="true">▶</span> {title.stream_url ? 'WATCH' : 'DETAILS'}</span>
                  </button>
                  <div className="title-details">
                    <div className="title-name-row">
                      <h3>{title.title}</h3>
                      <span className="title-rating">{title.rating || 'NR'}</span>
                    </div>
                    <p>{[title.release_year, title.genre].filter(Boolean).join(' · ') || 'Recently added'}</p>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>

      {selectedTitle && (
        <div className="modal-backdrop" onMouseDown={(event) => {
          if (event.target === event.currentTarget) setSelectedTitle(null);
        }}>
          <section className="watch-dialog" role="dialog" aria-modal="true" aria-labelledby="watch-title">
            <div className="dialog-heading">
              <div>
                <p className="eyebrow">NOW PLAYING</p>
                <h2 id="watch-title">{selectedTitle.title}</h2>
              </div>
              <button className="close-button" onClick={() => setSelectedTitle(null)} aria-label="Close player">×</button>
            </div>
            {selectedTitle.stream_url ? (
              <ShakaPlayer video={selectedTitle} />
            ) : (
              <div className="playback-unavailable" role="status">
                <span className="unavailable-icon" aria-hidden="true">▶</span>
                <p>A playback source has not been published for this title yet.</p>
              </div>
            )}
            <p className="watch-description">{selectedTitle.description || 'No description available.'}</p>
            <p className="watch-meta">
              {[selectedTitle.release_year, selectedTitle.genre, selectedTitle.rating].filter(Boolean).join(' · ')}
            </p>
          </section>
        </div>
      )}
    </>
  );
}

export default ViewerPage;