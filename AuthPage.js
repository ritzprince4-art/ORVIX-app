import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import { ArrowLeft, Loader } from 'lucide-react';
import { 
  signInWithGoogle, 
  auth 
} from '../firebase';
import { 
  createUserWithEmailAndPassword, 
  signInWithEmailAndPassword,
  updateProfile 
} from 'firebase/auth';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const AuthPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { role } = location.state || { role: 'customer' };
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleGoogleSignIn = async () => {
    setError('');
    setLoading(true);

    try {
      const result = await signInWithGoogle();
      if (result.success && result.user) {
        // Send user data to backend
        const userData = {
          uid: result.user.uid,
          email: result.user.email,
          name: result.user.displayName,
          picture: result.user.photoURL,
          role: role
        };

        await axios.post(
          `${BACKEND_URL}/api/auth/firebase-google`,
          userData,
          { withCredentials: true }
        );

        navigate(role === 'customer' ? '/customer/dashboard' : '/owner/dashboard');
      } else {
        setError(result.error || 'Google sign-in failed. Please try again.');
      }
    } catch (err) {
      console.error('Google sign-in error:', err);
      setError('Failed to sign in with Google. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleEmailAuth = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      let userCredential;
      
      if (isLogin) {
        // Login with email and password
        userCredential = await signInWithEmailAndPassword(auth, email, password);
      } else {
        // Sign up with email and password
        if (!name.trim()) {
          setError('Please enter your name');
          setLoading(false);
          return;
        }
        userCredential = await createUserWithEmailAndPassword(auth, email, password);
        
        // Update profile with name
        await updateProfile(userCredential.user, {
          displayName: name
        });
      }

      // Send user data to backend
      const userData = {
        uid: userCredential.user.uid,
        email: userCredential.user.email,
        name: userCredential.user.displayName || name,
        picture: userCredential.user.photoURL || null,
        role: role
      };

      await axios.post(
        `${BACKEND_URL}/api/auth/firebase-google`,
        userData,
        { withCredentials: true }
      );

      navigate(role === 'customer' ? '/customer/dashboard' : '/owner/dashboard');
    } catch (err) {
      console.error('Email auth error:', err);
      
      // Firebase error messages
      if (err.code === 'auth/email-already-in-use') {
        setError('This email is already registered. Please login instead.');
      } else if (err.code === 'auth/weak-password') {
        setError('Password should be at least 6 characters long.');
      } else if (err.code === 'auth/invalid-email') {
        setError('Please enter a valid email address.');
      } else if (err.code === 'auth/user-not-found') {
        setError('No account found with this email. Please sign up.');
      } else if (err.code === 'auth/wrong-password') {
        setError('Incorrect password. Please try again.');
      } else if (err.code === 'auth/invalid-credential') {
        setError('Invalid email or password. Please try again.');
      } else {
        setError(err.message || 'Authentication failed. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-black text-white flex items-center justify-center px-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="max-w-md w-full"
      >
        <button
          onClick={() => navigate('/')}
          data-testid="back-to-home-btn"
          className="flex items-center gap-2 text-sm text-zinc-400 hover:text-white mb-8 transition-colors"
        >
          <ArrowLeft size={16} />
          Back
        </button>

        <h1
          className="text-3xl sm:text-4xl font-light tracking-tight mb-2"
          style={{ fontFamily: 'Cormorant Garamond, serif' }}
        >
          {isLogin ? 'Welcome Back' : 'Create Account'}
        </h1>
        <p className="text-sm text-zinc-400 mb-8">
          {role === 'customer' ? 'Customer' : 'Salon Owner'} {isLogin ? 'Login' : 'Sign Up'}
        </p>

        {/* Google Sign-In Button */}
        <button
          onClick={handleGoogleSignIn}
          disabled={loading}
          data-testid="google-signin-btn"
          className="w-full py-4 px-6 bg-white text-black font-medium flex items-center justify-center gap-3 hover:bg-zinc-100 transition-colors mb-6 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <Loader size={20} className="animate-spin" />
          ) : (
            <>
              <svg width="20" height="20" viewBox="0 0 24 24">
                <path
                  fill="#4285F4"
                  d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                />
                <path
                  fill="#34A853"
                  d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                />
                <path
                  fill="#FBBC05"
                  d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
                />
                <path
                  fill="#EA4335"
                  d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
                />
              </svg>
              Continue with Google
            </>
          )}
        </button>

        {/* Divider */}
        <div className="flex items-center gap-4 mb-6">
          <div className="flex-1 h-px bg-zinc-800"></div>
          <p className="text-xs text-zinc-600">OR</p>
          <div className="flex-1 h-px bg-zinc-800"></div>
        </div>

        {/* Email/Password Form */}
        <form onSubmit={handleEmailAuth} className="space-y-4">
          {!isLogin && (
            <div>
              <label className="text-sm text-zinc-400 mb-2 block">Full Name</label>
              <input
                type="text"
                placeholder="John Doe"
                value={name}
                onChange={(e) => setName(e.target.value)}
                data-testid="name-input"
                required={!isLogin}
                className="w-full px-4 py-3 bg-[#0A0A0A] border border-zinc-800 focus:border-[#C9A227] focus:outline-none text-white"
              />
            </div>
          )}

          <div>
            <label className="text-sm text-zinc-400 mb-2 block">Email Address</label>
            <input
              type="email"
              placeholder="your@email.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              data-testid="email-input"
              required
              className="w-full px-4 py-3 bg-[#0A0A0A] border border-zinc-800 focus:border-[#C9A227] focus:outline-none text-white"
            />
          </div>

          <div>
            <label className="text-sm text-zinc-400 mb-2 block">Password</label>
            <input
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              data-testid="password-input"
              required
              minLength={6}
              className="w-full px-4 py-3 bg-[#0A0A0A] border border-zinc-800 focus:border-[#C9A227] focus:outline-none text-white"
            />
            {!isLogin && (
              <p className="text-xs text-zinc-500 mt-2">At least 6 characters</p>
            )}
          </div>

          {error && (
            <div className="p-3 bg-red-500/10 border border-red-500/30" data-testid="error-message">
              <p className="text-sm text-red-400">{error}</p>
            </div>
          )}

          <button
            type="submit"
            data-testid="submit-button"
            disabled={loading}
            className="w-full py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <Loader size={18} className="animate-spin" />
                {isLogin ? 'Logging in...' : 'Creating account...'}
              </>
            ) : (
              isLogin ? 'Login' : 'Sign Up'
            )}
          </button>
        </form>

        {/* Toggle Login/Signup */}
        <div className="mt-6 text-center">
          <p className="text-sm text-zinc-400">
            {isLogin ? "Don't have an account?" : 'Already have an account?'}{' '}
            <button
              onClick={() => {
                setIsLogin(!isLogin);
                setError('');
                setEmail('');
                setPassword('');
                setName('');
              }}
              data-testid="toggle-auth-mode"
              className="text-[#C9A227] hover:underline font-medium"
            >
              {isLogin ? 'Sign Up' : 'Login'}
            </button>
          </p>
        </div>
      </motion.div>
    </div>
  );
};

export const AuthCallback = () => {
  const navigate = useNavigate();

  React.useEffect(() => {
    const timer = setTimeout(() => {
      navigate('/', { replace: true });
    }, 2000);

    return () => clearTimeout(timer);
  }, [navigate]);

  return (
    <div className="min-h-screen bg-black text-white flex items-center justify-center">
      <div className="text-center">
        <div className="w-16 h-16 border-4 border-[#C9A227] border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
        <p className="text-zinc-400">Completing sign in...</p>
      </div>
    </div>
  );
};
