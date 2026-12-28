import { useState, useEffect } from 'react';
import { useProfile } from '../components/ProfileContext';
import { useNavigate } from 'react-router-dom';
import { useApi } from '../api';

function ProfileManagement() {
  const { profile, setProfile } = useProfile();
  const navigate = useNavigate();
  const { search, searchResults } = useApi();

  const [name, setName] = useState(profile?.name || '');
  const [isKidsMode, setIsKidsMode] = useState(profile?.is_kids_mode || false);
  const [pin, setPin] = useState(profile?.pin || '');
  const [newPin, setNewPin] = useState('');
  const [showPinModal, setShowPinModal] = useState(false);

  const handleProfileUpdate = () => {
    setProfile({
      ...profile,
      name: name,
      is_kids_mode: isKidsMode,
      pin: isKidsMode ? newPin : null,
    });
    setProfile(setProfile);
  };

  return (
    <div className="profile-management">
      <h2>Profile Management</h2>
      
      <div className="profile-form">
        <h3>Profile Name</h3>
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Profile name"
        />
      </div>
      
      <div className="kids-mode-toggle">
        <label>
          <input
            type="checkbox"
            checked={isKidsMode}
            onChange={(e) => setIsKidsMode(e.target.checked)}
          />
          {isKidsMode ? 'Kids Mode On' : 'Kids Mode Off'}
        </label>
      </div>
      
      {isKidsMode && !pin && (
        <div className="pin-required">
          <p>Kids mode requires a PIN</p>
          <input
            type="text"
            value={newPin}
            onChange={(e) => setNewPin(e.target.value)}
            placeholder="Enter 4-6 digit PIN"
          />
          <button onClick={() => setShowPinModal(!showPinModal)}>Set PIN</button>
        </div>
      </div>
      
      {showPinModal && (
        <div className="pin-modal">
          <h3>Set PIN for Kids Mode</h3>
          <input
            type="password"
            value={newPin}
            onChange={(e) => setNewPin(e.target.value)}
            placeholder="Enter 4-6 digit PIN"
          />
          <button onClick={() => {
            setProfile({
              ...profile,
              is_kids_mode: true,
              pin: newPin,
            });
            setShowPinModal(false);
          }>
            Set PIN
          </button>
          <button onClick={setShowPinModal}>Cancel</button>
        </div>
      </div>
      
      <div className="profile-actions">
        <button onClick={handleProfileUpdate} className="btn-save">
          Save Changes
        </button>
        <button onClick={logout}>Logout</button>
      </div>
    </div>
  );
}

export default ProfileManagement;