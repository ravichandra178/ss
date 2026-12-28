import { useEffect, useState } from 'react';
import { BrowserRouter, Navigate, NavLink, Route, Routes } from 'react-router-dom';
import ViewerPage from './App.jsx';
import AdminPage from './pages/AdminPage.jsx';
import BrandPage from './pages/BrandPage.jsx';

const defaultBrand = {
  name: 'OTT+',
  tagline: 'Stories worth staying in for.',
  logo_url: '',
  primary_color: '#090909',
  secondary_color: '#e50914',
  footer_text: 'OTT+ / STREAMING COLLECTION',
};

function AppShell() {
  const [brand, setBrand] = useState(defaultBrand);

  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/v1/brand', { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error('Brand settings unavailable');
        return response.json();
      })
      .then((settings) => setBrand((current) => ({ ...current, ...settings })))
      .catch((error) => {
        if (error.name !== 'AbortError') console.error(error);
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    document.title = brand.name || 'OTT+';
    const iconUrl = brand.favicon_url || brand.logo_url;
    let icon = document.querySelector('link[data-brand-favicon]');

    if (!icon && iconUrl) {
      icon = document.createElement('link');
      icon.rel = 'icon';
      icon.dataset.brandFavicon = 'true';
      document.head.appendChild(icon);
    }

    if (icon && iconUrl) icon.href = iconUrl;
    else if (icon) icon.remove();
  }, [brand.favicon_url, brand.logo_url, brand.name]);

  const navClassName = ({ isActive }) => `nav-link${isActive ? ' nav-link-active' : ''}`;

  return (
    <BrowserRouter>
      <div
        className="app-shell"
        style={{
          '--brand-accent': brand.secondary_color || '#e50914',
          '--brand-primary': brand.primary_color || '#090909',
        }}
      >
        <header className="topbar">
          <NavLink className="brand" to="/" aria-label={`${brand.name} home`}>
            {brand.logo_url ? (
              <img className="brand-logo" src={brand.logo_url} alt="" />
            ) : (
              <span className="brand-mark">{brand.name.slice(0, 1).toUpperCase()}</span>
            )}
            <span>{brand.name}</span>
          </NavLink>
          <nav className="primary-nav" aria-label="Main navigation">
            <NavLink className={navClassName} to="/" end>Watch</NavLink>
            <NavLink className={navClassName} to="/brand">Brand</NavLink>
            <NavLink className={navClassName} to="/admin">Admin</NavLink>
          </nav>
          <a className="docs-link" href="/api/v1/docs" target="_blank" rel="noreferrer">API docs</a>
        </header>

        <Routes>
          <Route path="/" element={<ViewerPage brand={brand} />} />
          <Route path="/index.html" element={<ViewerPage brand={brand} />} />
          <Route path="/brand" element={<BrandPage brand={brand} onBrandUpdated={setBrand} />} />
          <Route path="/admin" element={<AdminPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>

        <footer className="site-footer">
          <span>{brand.footer_text || `${brand.name} / STREAMING COLLECTION`}</span>
          <span>SELECT A TITLE TO WATCH</span>
        </footer>
      </div>
    </BrowserRouter>
  );
}

export default AppShell;