import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import { MapPin, Star, ArrowLeft } from 'lucide-react';
import { Navbar } from '../components/Navbar';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const SalonDetails = () => {
  const { salonId } = useParams();
  const navigate = useNavigate();
  const [salon, setSalon] = useState(null);
  const [services, setServices] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [selectedServices, setSelectedServices] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSalonDetails();
    fetchServices();
    fetchReviews();
  }, [salonId]);

  const fetchSalonDetails = async () => {
    try {
      const { data } = await axios.get(`${BACKEND_URL}/api/salons/${salonId}`, {
        withCredentials: true,
      });
      setSalon(data);
    } catch (error) {
      console.error('Error fetching salon:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchServices = async () => {
    try {
      const { data } = await axios.get(`${BACKEND_URL}/api/salons/${salonId}/services`, {
        withCredentials: true,
      });
      setServices(data);
    } catch (error) {
      console.error('Error fetching services:', error);
    }
  };

  const fetchReviews = async () => {
    try {
      const { data } = await axios.get(`${BACKEND_URL}/api/reviews/${salonId}`, {
        withCredentials: true,
      });
      setReviews(data);
    } catch (error) {
      console.error('Error fetching reviews:', error);
    }
  };

  const toggleService = (serviceId) => {
    setSelectedServices((prev) =>
      prev.includes(serviceId) ? prev.filter((id) => id !== serviceId) : [...prev, serviceId]
    );
  };

  const handleBooking = () => {
    if (selectedServices.length === 0) {
      alert('Please select at least one service');
      return;
    }
    navigate(`/booking/${salonId}`, { state: { selectedServices } });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-black text-white flex items-center justify-center">
        <p className="text-[#C9A227]">Loading...</p>
      </div>
    );
  }

  if (!salon) {
    return (
      <div className="min-h-screen bg-black text-white flex items-center justify-center">
        <p className="text-zinc-400">Salon not found</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-black text-white">
      <Navbar />
      <div className="pt-20">
        <div
          className="h-96 bg-cover bg-center relative"
          style={{
            backgroundImage: 'url(https://static.prod-images.emergentagent.com/jobs/711bf1c8-e26c-4f98-b484-f49017677b9f/images/616724c263fcf14eecc0b101c68f3bf4d148fe6da1bdc8be483652f10d105f33.png)',
          }}
        >
          <div className="absolute inset-0 bg-black/60"></div>
          <div className="relative z-10 h-full flex items-end max-w-7xl mx-auto px-6 pb-12">
            <div>
              <button
                onClick={() => navigate(-1)}
                data-testid="back-button"
                className="flex items-center gap-2 text-sm text-zinc-300 hover:text-white mb-4 transition-colors"
              >
                <ArrowLeft size={16} />
                Back
              </button>
              <h1
                className="text-4xl sm:text-5xl font-light tracking-tighter mb-4"
                style={{ fontFamily: 'Cormorant Garamond, serif' }}
              >
                {salon.name}
              </h1>
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2">
                  <MapPin size={16} className="text-[#C9A227]" />
                  <span className="text-sm text-zinc-300">{salon.address}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Star size={16} className="text-[#C9A227] fill-[#C9A227]" />
                  <span className="text-sm text-[#C9A227]">{salon.rating.toFixed(1)}</span>
                  <span className="text-sm text-zinc-400">({salon.total_reviews} reviews)</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-6 py-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="mb-12"
          >
            <h2
              className="text-2xl sm:text-3xl font-light tracking-tight mb-6"
              style={{ fontFamily: 'Cormorant Garamond, serif' }}
            >
              Services
            </h2>
            {services.length === 0 ? (
              <p className="text-zinc-400">No services available</p>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {services.map((service) => (
                  <div
                    key={service.id}
                    onClick={() => toggleService(service.id)}
                    data-testid={`service-${service.id}`}
                    className={`p-6 bg-[#0A0A0A] border transition-all duration-300 cursor-pointer ${
                      selectedServices.includes(service.id)
                        ? 'border-[#C9A227] bg-[#C9A227]/10'
                        : 'border-white/5 hover:border-[#C9A227]/30'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="text-lg font-medium mb-1">{service.name}</h3>
                        <p className="text-[#C9A227] text-lg font-medium">₹{service.price}</p>
                      </div>
                      <div
                        className={`w-6 h-6 border-2 transition-all ${
                          selectedServices.includes(service.id)
                            ? 'bg-[#C9A227] border-[#C9A227]'
                            : 'border-white/30'
                        }`}
                      >
                        {selectedServices.includes(service.id) && (
                          <svg className="w-full h-full text-black" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                          </svg>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {services.length > 0 && (
              <button
                onClick={handleBooking}
                data-testid="proceed-booking-btn"
                disabled={selectedServices.length === 0}
                className="mt-8 px-8 py-4 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Proceed to Booking ({selectedServices.length} selected)
              </button>
            )}
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
          >
            <h2
              className="text-2xl sm:text-3xl font-light tracking-tight mb-6"
              style={{ fontFamily: 'Cormorant Garamond, serif' }}
            >
              Reviews
            </h2>
            {reviews.length === 0 ? (
              <p className="text-zinc-400">No reviews yet</p>
            ) : (
              <div className="space-y-4">
                {reviews.map((review, index) => (
                  <div key={index} className="p-6 bg-[#0A0A0A] border border-white/5">
                    <div className="flex items-center gap-2 mb-2">
                      {[...Array(5)].map((_, i) => (
                        <Star
                          key={i}
                          size={14}
                          className={i < review.rating ? 'text-[#C9A227] fill-[#C9A227]' : 'text-zinc-600'}
                        />
                      ))}
                    </div>
                    <p className="text-sm text-zinc-300">{review.comment}</p>
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        </div>
      </div>
    </div>
  );
};