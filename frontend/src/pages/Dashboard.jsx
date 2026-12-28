import { useEffect, useState } from 'react';
import { useAuth } from '../components/AuthContext';
import { useProfile } from '../components/ProfileContext';
import { useNavigate } from 'react-router-dom';

function Dashboard() {
  const { user, logout } = useAuth();
  const { profile, setProfile } = useProfile();
  const navigate = useNavigate();

  // Check auth on mount
  useEffect(() => {
    if (!user) {
      navigate('/login');
    }
  }, [user, navigate]);

  // Handle profile changes
  useEffect(() => {
    if (profile) {
      // Update any global state or trigger re-renders
    }
  }, [profile]);

  return (
    <div className="dashboard">
      <div className="sidebar">
        <h2>OTT Platform</h2>
        <nav>
          <nav>
            <a href="/dashboard" onClick={navigate('/dashboard')}>Dashboard</a>
            <a href="/profiles" onClick={navigate('/profiles')}>Profiles</a>
            <a href="/search" onClick={navigate('/search')}>Search</a>
            <a href="/watch-later" onClick={navigate('/watch-later')}>Watch Later</a>
            <a href="#" onClick={logout}>Logout</a>
          </nav>
        </nav>
      </div>
      <div className="content">
        <h1>Welcome, {user?.name}</h1>
        <p>Welcome to OTT Platform</p>
      </div>
    </div>
  );
}

export default Dashboard;