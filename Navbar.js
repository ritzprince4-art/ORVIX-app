import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { LogOut } from 'lucide-react';

export const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-black/60 backdrop-blur-2xl border-b border-white/10">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <Link to="/" className="text-2xl font-light tracking-tighter" style={{fontFamily: 'Cormorant Garamond, serif'}}>
          <span className="text-white">ORVIX</span>
        </Link>
        {user && (
          <div className="flex items-center gap-6">
            <span className="text-sm text-zinc-400">{user.name}</span>
            <button
              onClick={handleLogout}
              data-testid="logout-button"
              className="flex items-center gap-2 px-4 py-2 bg-transparent border border-[#C9A227]/50 text-[#C9A227] hover:bg-[#C9A227]/10 transition-colors"
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        )}
      </div>
    </nav>
  );
};