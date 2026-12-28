import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../components/AuthContext';

function Layout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (!user) {
      navigate('/login');
    }
  }, [user, navigate]);

  return (
    <div className="layout">
      <header>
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
              )
            }
          </nav>
        </header>
        <main className="content">
          {children}
        </main>
      </div>
    </div>
  );
}

export default Layout;