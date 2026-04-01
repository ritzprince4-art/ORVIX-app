import React, { useState } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import { Calendar as CalendarIcon, Clock } from 'lucide-react';
import { Navbar } from '../components/Navbar';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const TIME_SLOTS = [
  '09:00', '09:25', '09:50', '10:15', '10:40', '11:05', '11:30', '11:55',
  '12:20', '12:45', '13:10', '13:35', '14:00', '14:25', '14:50', '15:15',
  '15:40', '16:05', '16:30', '16:55', '17:20', '17:45', '18:10', '18:35',
];

export const BookingPage = () => {
  const { salonId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { selectedServices } = location.state || { selectedServices: [] };
  
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [selectedTime, setSelectedTime] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleBooking = async () => {
    if (!selectedTime) {
      setError('Please select a time slot');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const { data } = await axios.post(
        `${BACKEND_URL}/api/bookings`,
        {
          salon_id: salonId,
          service_ids: selectedServices,
          slot_time: selectedTime,
          date: selectedDate,
        },
        { withCredentials: true }
      );

      navigate('/payment', { state: { bookingId: data.id, totalAmount: data.total_amount } });
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create booking');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-black text-white">
      <Navbar />
      <div className="pt-20 px-6 pb-12">
        <div className="max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <p className="text-xs uppercase tracking-[0.2em] text-[#C9A227] mb-4">BOOKING</p>
            <h1
              className="text-4xl sm:text-5xl font-light tracking-tighter mb-8"
              style={{ fontFamily: 'Cormorant Garamond, serif' }}
            >
              Select Your Slot
            </h1>

            <div className="bg-[#0A0A0A] border border-white/5 p-8 mb-8">
              <div className="mb-8">
                <label className="flex items-center gap-2 text-sm text-zinc-400 mb-3">
                  <CalendarIcon size={16} className="text-[#C9A227]" />
                  Select Date
                </label>
                <input
                  type="date"
                  value={selectedDate}
                  onChange={(e) => setSelectedDate(e.target.value)}
                  min={new Date().toISOString().split('T')[0]}
                  data-testid="date-input"
                  className="w-full px-4 py-3 bg-black border border-white/10 focus:border-[#C9A227] focus:outline-none focus:ring-1 focus:ring-[#C9A227]/50 text-white"
                />
              </div>

              <div>
                <label className="flex items-center gap-2 text-sm text-zinc-400 mb-3">
                  <Clock size={16} className="text-[#C9A227]" />
                  Select Time Slot (25 minutes)
                </label>
                <div className="grid grid-cols-4 sm:grid-cols-6 gap-2">
                  {TIME_SLOTS.map((slot) => (
                    <button
                      key={slot}
                      onClick={() => setSelectedTime(slot)}
                      data-testid={`time-slot-${slot}`}
                      className={`py-2 text-sm border transition-all ${
                        selectedTime === slot
                          ? 'bg-[#C9A227] text-black border-[#C9A227]'
                          : 'bg-transparent border-white/10 text-zinc-400 hover:border-[#C9A227]/30'
                      }`}
                    >
                      {slot}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="bg-[#0A0A0A] border border-white/5 p-8 mb-8">
              <h3 className="text-xl font-medium mb-4" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                Booking Summary
              </h3>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between text-zinc-300">
                  <span>Service Charges</span>
                  <span>Calculated at next step</span>
                </div>
                <div className="flex justify-between text-zinc-300">
                  <span>Platform Fee (10%)</span>
                  <span>Calculated at next step</span>
                </div>
                <div className="flex justify-between text-zinc-300">
                  <span>GST (18% on platform fee)</span>
                  <span>Calculated at next step</span>
                </div>
                <div className="border-t border-white/10 pt-3 mt-3">
                  <div className="flex justify-between text-[#C9A227] font-medium mb-2">
                    <span>Slot Booking Charge</span>
                    <span>₹100</span>
                  </div>
                  <p className="text-xs text-zinc-500 leading-relaxed">
                    • ₹100 is a non-refundable slot confirmation charge<br/>
                    • This amount will be <span className="text-[#C9A227]">INCLUDED</span> in your final total payment<br/>
                    • You pay the full amount upfront (services + fees + ₹100)<br/>
                    • If you don't attend, only ₹100 is deducted from refund
                  </p>
                </div>
              </div>
            </div>

            {error && <p className="text-sm text-red-400 mb-4" data-testid="booking-error">{error}</p>}

            <button
              onClick={handleBooking}
              disabled={loading || !selectedTime}
              data-testid="confirm-booking-btn"
              className="w-full py-4 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Processing...' : 'Proceed to Payment'}
            </button>
          </motion.div>
        </div>
      </div>
    </div>
  );
};