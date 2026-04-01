import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import { CreditCard, CheckCircle } from 'lucide-react';
import { Navbar } from '../components/Navbar';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const PaymentPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { bookingId, totalAmount } = location.state || {};
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!bookingId) {
      navigate('/customer/dashboard');
    }
  }, [bookingId, navigate]);

  const handlePayment = async () => {
    setLoading(true);
    setError('');

    try {
      const originUrl = window.location.origin;
      const { data } = await axios.post(
        `${BACKEND_URL}/api/payments/checkout`,
        {
          booking_id: bookingId,
          origin_url: originUrl,
        },
        { withCredentials: true }
      );

      window.location.href = data.url;
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to initiate payment');
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-black text-white">
      <Navbar />
      <div className="pt-20 px-6 pb-12">
        <div className="max-w-2xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <p className="text-xs uppercase tracking-[0.2em] text-[#C9A227] mb-4">PAYMENT</p>
            <h1
              className="text-4xl sm:text-5xl font-light tracking-tighter mb-8"
              style={{ fontFamily: 'Cormorant Garamond, serif' }}
            >
              Complete Your Booking
            </h1>

            <div className="bg-[#0A0A0A] border border-white/5 p-8 mb-8">
              <h3 className="text-xl font-medium mb-4" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                Payment Breakdown
              </h3>
              <div className="space-y-3">
                <div className="flex justify-between text-zinc-300">
                  <span>Total Amount</span>
                  <span className="text-[#C9A227] text-xl font-medium">₹{totalAmount?.toFixed(2)}</span>
                </div>
                <div className="border-t border-white/10 pt-3 space-y-2 text-sm">
                  <p className="text-zinc-500">This includes:</p>
                  <div className="flex justify-between text-zinc-400">
                    <span>• Service charges</span>
                    <span>As selected</span>
                  </div>
                  <div className="flex justify-between text-zinc-400">
                    <span>• Platform fee (10%)</span>
                    <span>Included</span>
                  </div>
                  <div className="flex justify-between text-zinc-400">
                    <span>• GST (18% on platform fee)</span>
                    <span>Included</span>
                  </div>
                  <div className="flex justify-between text-[#C9A227]">
                    <span>• Slot booking charge (₹100)</span>
                    <span>Included</span>
                  </div>
                  <p className="text-xs text-zinc-600 mt-3 p-3 bg-black/50 border border-zinc-800">
                    <strong className="text-[#C9A227]">Refund Policy:</strong> If you don't attend your appointment, you'll receive a full refund minus the ₹100 slot booking charge.
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-[#0A0A0A] border border-white/5 p-8 mb-8">
              <h3 className="text-lg font-medium mb-4">Accepted Payment Methods</h3>
              <div className="flex flex-wrap gap-4">
                <div className="px-4 py-2 bg-black border border-white/10 text-sm">UPI</div>
                <div className="px-4 py-2 bg-black border border-white/10 text-sm">Credit Card</div>
                <div className="px-4 py-2 bg-black border border-white/10 text-sm">Debit Card</div>
                <div className="px-4 py-2 bg-black border border-white/10 text-sm">PhonePe</div>
                <div className="px-4 py-2 bg-black border border-white/10 text-sm">Google Pay</div>
                <div className="px-4 py-2 bg-black border border-white/10 text-sm">Paytm</div>
              </div>
            </div>

            {error && <p className="text-sm text-red-400 mb-4" data-testid="payment-error">{error}</p>}

            <button
              onClick={handlePayment}
              disabled={loading}
              data-testid="pay-now-btn"
              className="w-full py-4 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors disabled:opacity-50 flex items-center justify-center gap-3"
            >
              <CreditCard size={20} />
              {loading ? 'Redirecting to payment...' : `Pay ₹${totalAmount?.toFixed(2)}`}
            </button>
          </motion.div>
        </div>
      </div>
    </div>
  );
};

export const PaymentSuccess = () => {
  const navigate = useNavigate();
  const [status, setStatus] = useState('checking');
  const [paymentDetails, setPaymentDetails] = useState(null);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const sessionId = params.get('session_id');

    if (sessionId) {
      checkPaymentStatus(sessionId);
    }
  }, []);

  const checkPaymentStatus = async (sessionId, attempt = 0) => {
    if (attempt >= 5) {
      setStatus('timeout');
      return;
    }

    try {
      const { data } = await axios.get(
        `${BACKEND_URL}/api/payments/status/${sessionId}`,
        { withCredentials: true }
      );

      if (data.payment_status === 'paid') {
        setStatus('success');
        setPaymentDetails(data);
      } else if (data.status === 'expired') {
        setStatus('failed');
      } else {
        setTimeout(() => checkPaymentStatus(sessionId, attempt + 1), 2000);
      }
    } catch (error) {
      console.error('Error checking payment:', error);
      setStatus('error');
    }
  };

  return (
    <div className="min-h-screen bg-black text-white">
      <Navbar />
      <div className="pt-20 px-6 pb-12 flex items-center justify-center min-h-[calc(100vh-80px)]">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6 }}
          className="max-w-md w-full bg-[#0A0A0A] border border-white/5 p-12 text-center"
        >
          {status === 'checking' && (
            <>
              <div className="w-16 h-16 border-4 border-[#C9A227] border-t-transparent rounded-full animate-spin mx-auto mb-6"></div>
              <h2 className="text-2xl font-light mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                Verifying Payment
              </h2>
              <p className="text-sm text-zinc-400">Please wait...</p>
            </>
          )}

          {status === 'success' && (
            <>
              <CheckCircle size={64} className="text-[#10B981] mx-auto mb-6" />
              <h2 className="text-2xl font-light mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                Payment Successful!
              </h2>
              <p className="text-sm text-zinc-400 mb-6">Your booking has been confirmed.</p>
              {paymentDetails && (
                <p className="text-[#C9A227] text-xl font-medium mb-6">
                  ₹{(paymentDetails.amount / 100).toFixed(2)}
                </p>
              )}
              <button
                onClick={() => navigate('/customer/dashboard')}
                data-testid="back-to-dashboard-btn"
                className="w-full py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors"
              >
                Back to Dashboard
              </button>
            </>
          )}

          {(status === 'failed' || status === 'error' || status === 'timeout') && (
            <>
              <div className="w-16 h-16 rounded-full bg-red-500/20 flex items-center justify-center mx-auto mb-6">
                <span className="text-red-500 text-3xl">✕</span>
              </div>
              <h2 className="text-2xl font-light mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                Payment {status === 'timeout' ? 'Timeout' : 'Failed'}
              </h2>
              <p className="text-sm text-zinc-400 mb-6">
                {status === 'timeout'
                  ? 'Payment verification timed out. Please check your booking status.'
                  : 'Something went wrong with your payment.'}
              </p>
              <button
                onClick={() => navigate('/customer/dashboard')}
                className="w-full py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors"
              >
                Back to Dashboard
              </button>
            </>
          )}
        </motion.div>
      </div>
    </div>
  );
};

export const PaymentCancel = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-black text-white">
      <Navbar />
      <div className="pt-20 px-6 pb-12 flex items-center justify-center min-h-[calc(100vh-80px)]">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6 }}
          className="max-w-md w-full bg-[#0A0A0A] border border-white/5 p-12 text-center"
        >
          <div className="w-16 h-16 rounded-full bg-zinc-800 flex items-center justify-center mx-auto mb-6">
            <span className="text-zinc-400 text-3xl">✕</span>
          </div>
          <h2 className="text-2xl font-light mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
            Payment Cancelled
          </h2>
          <p className="text-sm text-zinc-400 mb-6">Your payment was cancelled. No charges were made.</p>
          <button
            onClick={() => navigate('/customer/dashboard')}
            data-testid="back-to-dashboard-cancel-btn"
            className="w-full py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors"
          >
            Back to Dashboard
          </button>
        </motion.div>
      </div>
    </div>
  );
};