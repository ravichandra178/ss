import { useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../components/AuthContext';
import { useProfile } from '../components/ProfileContext';

function App() {
  const { user, logout } = useAuth();
  const { profile, setProfile } = useProfile();
  const navigate = useNavigate();
  const location = useLocation();

  // Check auth on mount
  useEffect(() => {
    // In a real app, would check auth state
    // For now, just navigate based on role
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

  return null; // Layout will be rendered by child routes
}

export default App;