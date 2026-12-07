import { useState, useEffect, useCallback } from 'react';
import { AuthContext } from './authContextInstance';
import { api } from '../api/client';
import { PRESET_USERS } from './presets';

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => {
    return localStorage.getItem('adaptlearn_token') || null;
  });

  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('adaptlearn_user');
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch {
        return null;
      }
    }
    return null;
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Sync token and user to localStorage
  useEffect(() => {
    if (token) {
      localStorage.setItem('adaptlearn_token', token);
    } else {
      localStorage.removeItem('adaptlearn_token');
    }
    if (user) {
      localStorage.setItem('adaptlearn_user', JSON.stringify(user));
    } else {
      localStorage.removeItem('adaptlearn_user');
    }
  }, [token, user]);

  const logout = useCallback(() => {
    setUser(null);
    setToken(null);
    setError(null);
    localStorage.removeItem('adaptlearn_user');
    localStorage.removeItem('adaptlearn_token');
  }, []);

  // Verify stored token on mount using GET /api/v1/auth/me
  useEffect(() => {
    let active = true;
    const initialToken = localStorage.getItem('adaptlearn_token');
    if (initialToken) {
      api.getMe()
        .then((profile) => {
          if (active && profile) {
            setUser(profile);
          }
        })
        .catch((err) => {
          if (active && (err.status === 401 || err.status === 403)) {
            logout();
          }
        });
    }

    // Listen for unauthorized events emitted by API client
    const handleUnauthorized = () => {
      logout();
    };
    if (typeof window !== 'undefined') {
      window.addEventListener('adaptlearn:auth:unauthorized', handleUnauthorized);
    }

    return () => {
      active = false;
      if (typeof window !== 'undefined') {
        window.removeEventListener('adaptlearn:auth:unauthorized', handleUnauthorized);
      }
    };
  }, [logout]);

  const login = async (email, password) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.login(email, password);
      // Backend returns TokenResponse: { access_token, token_type, user: { id, name, email, role } }
      const accessToken = response.access_token;
      const profile = response.user;
      setToken(accessToken);
      setUser(profile);
      return profile;
    } catch (err) {
      const message = err.message || 'Authentication failed. Please verify credentials.';
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const register = async (payload) => {
    setLoading(true);
    setError(null);
    try {
      // Backend returns UserResponse: { id, name, email, role }
      const createdUser = await api.register(payload);
      // Automatically log in upon successful registration
      const loginRes = await api.login(payload.email, payload.password);
      setToken(loginRes.access_token);
      setUser(loginRes.user);
      return createdUser;
    } catch (err) {
      const message = err.message || 'Registration failed.';
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const switchPreset = async (presetKey) => {
    const preset = PRESET_USERS[presetKey] || PRESET_USERS.student;
    return login(preset.email, preset.password);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: Boolean(token && user),
        loading,
        error,
        login,
        register,
        logout,
        switchPreset,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
