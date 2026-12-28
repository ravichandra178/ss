import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useProfile } from '../components/ProfileContext';
import { useApi } from '../api';
import VideoGrid from '../components/VideoGrid';
import { useAuth } from '../components/AuthContext';
import { useNavigate } from 'react-router-dom';

function Home() {
  const { user, logout } = useAuth();
  const { profile } = useProfile();
  const navigate = useNavigate();

  // Check auth on mount
  useEffect(() => {
    if (!user) {
      navigate('/login');
    }
  }, [user, navigate]);

  // In a real app, would fetch videos from API
  // For now, use placeholder data
  const [videos, setVideos] = useState([
    { id: '1', title: 'Ocean Sunrise', duration: 120, duration: 120, genre: 'Nature', thumbnail: '/poster/1' },
    { id: '2', title: 'City Sunset', title: 'City Sunset', duration: 180, genre: 'Cityscape' },
    { id: '3', title: 'Mountain Trail', title: 'Mountain Trail', duration: 180, genre: 'Outdoors' },
    { id: '4', title: 'Kitchen Demo', title: 'Kitchen Demo', duration: 90, genre: 'Cooking' },
    { id: '5', title: 'Space Documentary', title: 'Space Documentary', duration: 300, genre: 'Documentary' },
  ];

  return (
    <div className="home-page">
      <header className="header">
        <h1>OTT Platform</h1>
        <nav>
          {user ? (
            <>
              <span>Welcome, {user.name}</span>
              <button onClick={logout} className="logout-btn">Logout</button>
            </>
            : (
              <>
                <a href="/login">Login</a>
                <a href="/register">Register</a>
              </>
            )
          }
        </nav>
      </header>
      
      <section className="hero">
        <h1>Welcome to OTT Platform</h1>
        <p>Stream your favorite movies and series</p>
      </section>
      
      <section className="video-grid">
        {videos.map((video) => (
          <VideoCard key={video.id} video={video} />
        )}
      </section>
    </div>
  );
}

export default Home;