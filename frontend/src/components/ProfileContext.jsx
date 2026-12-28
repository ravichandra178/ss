import { createContext, useState, useEffect } from 'react';
import { api } from '../api';

const ProfileContext = createContext();

const defaultProfile = {
  id: '',
  name: '',
  is_kids_mode: false,
  pin: null,
  watch_progress: {},
  favorites: [],
};

const defaultContext = {
  profile: defaultProfile,
  setProfile: (profile) => {},
};

const ProfileContext = createContext(defaultContext);

export const useProfile = () => useContext(ProfileContext);

export const ProfileProvider = ({ children }) => {
  const [profile, setProfile] = useState(defaultProfile);

  useEffect(() => {
    // In a real app, would fetch profile from API
    // For now, use default profile
    const storedProfile = localStorage.getItem('ott_profile');
    if (storedProfile) {
      setProfile(JSON.parse(storedProfile));
    }
  }, []);

  const updateProfile = (newProfile) => {
    setProfile(newProfile);
    localStorage.setItem('ott_profile', JSON.stringify(newProfile));
  };

  return (
    <ProfileContext.Provider value={{ profile, setProfile: updateProfile }}>
      {children}
    </ProfileContext.Provider>
  );
};

export default ProfileProvider;