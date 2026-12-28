import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { useAuth } from '../contexts/authContext';
import Layout from './Layout';
import Home from './pages/Home';
import Browse from './pages/Browse';
import Profile from './pages/Profile';
import Search from './pages/Search';
import Login from './pages/Login';
import Register from './pages/Register';
import WatchProgress from './pages/WatchProgress';
import Recommendations from './pages/Recommendations';

const App = () => {
  const { user, login, logout } = useAuth();
  const [navLanguage, setNavLanguage] = useState('en');

  const handleLanguageChange = (lang) => {
    setNavLanguage(lang);
  };

  return (
    <BrowserRouter>
      <Layout title="OTT Platform">
        <nav className="navbar">
          <Link to="/">Home</Link>
          <Link to="/browse">Browse</Link>
          <Link to="/profiles">Profiles</Link>
          <Link to="/search">Search</Link>
          {${'nav.user'} ? (
            <Button small outline>
              ${'${'nav.user.name'}}
            </Button>
          ) : null}
          <Button small onClick={() => logout()}>
            Logout
          </Button>
        </nav>
        <nav className="navbar">
          <Link to="/terms">Terms</Link>
          <Link to="/privacy">Privacy</Link>
          <Link to="/help">Help</Link>
        </nav>
      </nav>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/browse" element={<Browse />} />
          <Route path="/profiles" element={<Profile />} />
          <Route path="/search" element={<Search />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/watch-progress" element={<WatchProgress />} />
          <Route path="/recommendations" element={<Recommendations />} />
        </Routes>
      </main>
    </div>
  );
};

export default App;