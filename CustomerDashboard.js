import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import { MapPin, Star, Calendar } from 'lucide-react';
import { Navbar } from '../components/Navbar';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const CustomerDashboard = () => {
  const [salons, setSalons] = useState([]);
  const [loading, setLoading] = useState(true);
  const [userLocation, setUserLocation] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const location = {
            lat: position.coords.latitude,
            lng: position.coords.longitude,
          };
          setUserLocation(location);
          fetchNearbySalons(location.lat, location.lng);
        },
        (error) => {
          console.error('Error getting location:', error);
          fetchNearbySalons(28.6139, 77.2090);
        }
      );
    } else {
      fetchNearbySalons(28.6139, 77.2090);
    }
  }, []);

  const fetchNearbySalons = async (lat, lng) => {
    try {
      const { data } = await axios.get(
        `${BACKEND_URL}/api/salons/nearby?lat=${lat}&lng=${lng}&radius=10`,
        { withCredentials: true }
      );
      setSalons(data);
    } catch (error) {
      console.error('Error fetching salons:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-black text-white">
      <Navbar />
      <div className="pt-20 px-6 pb-12">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="mb-12"
          >
            <p className="text-xs uppercase tracking-[0.2em] text-[#C9A227] mb-4">DISCOVER</p>
            <h1
              className="text-4xl sm:text-5xl font-light tracking-tighter mb-4"
              style={{ fontFamily: 'Cormorant Garamond, serif' }}
            >
              Nearby Luxury Salons
            </h1>
            <p className="text-base text-zinc-400">Premium grooming experiences near you</p>
          </motion.div>

          {loading ? (
            <div className="text-center py-20">
              <p className="text-[#C9A227]">Loading salons...</p>
            </div>
          ) : salons.length === 0 ? (
            <div className="text-center py-20">
              <p className="text-zinc-400">No salons found nearby. Try adjusting your location.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {salons.map((salon, index) => (
                <motion.div
                  key={salon.id || index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: index * 0.1 }}
                  onClick={() => navigate(`/salon/${salon.id}`)}
                  data-testid={`salon-card-${index}`}
                  className="bg-[#0A0A0A] border border-white/5 hover:border-[#C9A227]/30 transition-all duration-300 p-6 cursor-pointer hover:-translate-y-1"
                >
                  <div
                    className="h-48 mb-4 bg-cover bg-center"
                    style={{
                      backgroundImage: 'url(https://static.prod-images.emergentagent.com/jobs/711bf1c8-e26c-4f98-b484-f49017677b9f/images/616724c263fcf14eecc0b101c68f3bf4d148fe6da1bdc8be483652f10d105f33.png)',
                    }}
                  ></div>
                  <h3 className="text-xl font-medium mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                    {salon.name}
                  </h3>
                  <div className="flex items-center gap-2 text-sm text-zinc-400 mb-2">
                    <MapPin size={14} />
                    <span>{salon.address}</span>
                  </div>
                  <div className="flex items-center gap-2 text-sm">
                    <Star size={14} className="text-[#C9A227] fill-[#C9A227]" />
                    <span className="text-[#C9A227]">{salon.rating.toFixed(1)}</span>
                    <span className="text-zinc-400">({salon.total_reviews} reviews)</span>
                  </div>
                  <button
                    data-testid={`book-now-btn-${index}`}
                    className="w-full mt-4 py-2 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors"
                  >
                    Book Now
                  </button>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};