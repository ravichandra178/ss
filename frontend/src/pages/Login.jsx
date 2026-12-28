import { useState, useEffect, useNavigate } from 'react';
import { useAuth } from '../components/AuthContext';

function Login() {
  const { login, user } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [error, setError] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    
    try {
      const response = await fetch('/api/v1/auth/send-otp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ contact: email })
      };
      
      const data = await response.json();
      
      // In a real app, would send OTP via SMS/email and wait for user input
      // For now, auto-login with a test OTP
      if (response.ok) {
        setOtp('123456'); // Test OTP
        // Simulate OTP verification
        const verifyResponse = await fetch('/api/v1/auth/verify-otp', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ contact: email, code: '123456' })
        };
        const verifyData = await verifyResponse.json();
        
        if (verifyData.detail === 'OTP verified') {
          // Log in the user
          login({
            id: '1',
            name: 'Test User',
            email: email,
            is_kids_mode: false,
            pin: null
          });
          navigate('/dashboard');
        } else {
          setError('Invalid OTP');
        }
      } else {
        setError('Failed to send OTP');
      }
    } catch (error) {
      setError('Network error');
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <h2>Sign In</h2>
        {error && <div className="error">{error}</div>}
        <form onSubmit={handleLogin}>
          <div className="form-group">
            <label>Email</label>
            <input 
              type="email" 
              value={email} 
              onChange={(e) => setEmail(e.target.value)} 
              required
            />
          </div>
          <div className="form-group">
            <label>Enter OTP</label>
            <input 
              type="text" 
              value={otp} 
              onChange={(e) => setOtp(e.target.value)} 
              required
            />
            <button type="submit">Verify OTP</button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default Login;