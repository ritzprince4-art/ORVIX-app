import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { DollarSign, Calendar, MapPin, Plus } from 'lucide-react';
import { Navbar } from '../components/Navbar';
import { LocationPicker } from '../components/LocationPicker';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const OwnerDashboard = () => {
  const [analytics, setAnalytics] = useState(null);
  const [salons, setSalons] = useState([]);
  const [showSalonModal, setShowSalonModal] = useState(false);
  const [showServiceModal, setShowServiceModal] = useState(false);
  const [selectedSalon, setSelectedSalon] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
    fetchSalons();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const { data } = await axios.get(`${BACKEND_URL}/api/owner/analytics`, {
        withCredentials: true,
      });
      setAnalytics(data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchSalons = async () => {
    try {
      const { data } = await axios.get(`${BACKEND_URL}/api/auth/me`, {
        withCredentials: true,
      });
      
      const response = await axios.get(`${BACKEND_URL}/api/salons/nearby?lat=28.6139&lng=77.2090&radius=1000`, {
        withCredentials: true,
      });
      
      const userSalons = response.data.filter(salon => salon.owner_id === data.id);
      setSalons(userSalons);
    } catch (error) {
      console.error('Error fetching salons:', error);
    }
  };

  const incomeData = analytics ? [
    { name: 'Daily', amount: analytics.daily_income },
    { name: 'Weekly', amount: analytics.weekly_income },
    { name: 'Monthly', amount: analytics.monthly_income },
    { name: 'Yearly', amount: analytics.yearly_income },
  ] : [];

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
            <div className="flex items-center justify-between mb-4">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-[#C9A227] mb-2">ANALYTICS</p>
                <h1
                  className="text-4xl sm:text-5xl font-light tracking-tighter"
                  style={{ fontFamily: 'Cormorant Garamond, serif' }}
                >
                  Salon Dashboard
                </h1>
              </div>
              <button
                onClick={() => setShowSalonModal(true)}
                data-testid="add-salon-btn"
                className="px-6 py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors flex items-center gap-2"
              >
                <Plus size={18} />
                Add Salon
              </button>
            </div>
          </motion.div>

          {loading ? (
            <div className="text-center py-20">
              <p className="text-[#C9A227]">Loading analytics...</p>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: 0.1 }}
                  className="bg-[#0A0A0A] border border-white/5 p-6"
                  data-testid="daily-income-card"
                >
                  <div className="flex items-center gap-3 mb-3">
                    <DollarSign size={20} className="text-[#C9A227]" />
                    <p className="text-sm text-zinc-400">Daily Income</p>
                  </div>
                  <p className="text-3xl font-light text-[#C9A227]" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                    ₹{analytics?.daily_income?.toFixed(2) || '0.00'}
                  </p>
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: 0.2 }}
                  className="bg-[#0A0A0A] border border-white/5 p-6"
                >
                  <div className="flex items-center gap-3 mb-3">
                    <Calendar size={20} className="text-[#C9A227]" />
                    <p className="text-sm text-zinc-400">Weekly Income</p>
                  </div>
                  <p className="text-3xl font-light text-[#C9A227]" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                    ₹{analytics?.weekly_income?.toFixed(2) || '0.00'}
                  </p>
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: 0.3 }}
                  className="bg-[#0A0A0A] border border-white/5 p-6"
                >
                  <div className="flex items-center gap-3 mb-3">
                    <DollarSign size={20} className="text-[#C9A227]" />
                    <p className="text-sm text-zinc-400">Monthly Income</p>
                  </div>
                  <p className="text-3xl font-light text-[#C9A227]" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                    ₹{analytics?.monthly_income?.toFixed(2) || '0.00'}
                  </p>
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: 0.4 }}
                  className="bg-[#0A0A0A] border border-white/5 p-6"
                >
                  <div className="flex items-center gap-3 mb-3">
                    <Calendar size={20} className="text-[#C9A227]" />
                    <p className="text-sm text-zinc-400">Total Bookings</p>
                  </div>
                  <p className="text-3xl font-light text-[#C9A227]" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                    {analytics?.total_bookings || 0}
                  </p>
                </motion.div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-12">
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: 0.5 }}
                  className="bg-[#0A0A0A] border border-white/5 p-6"
                >
                  <h3 className="text-xl font-medium mb-6" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                    Income Overview
                  </h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={incomeData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                      <XAxis dataKey="name" stroke="#A1A1AA" />
                      <YAxis stroke="#A1A1AA" />
                      <Tooltip
                        contentStyle={{ backgroundColor: '#0A0A0A', border: '1px solid rgba(201,162,39,0.3)' }}
                        labelStyle={{ color: '#C9A227' }}
                      />
                      <Bar dataKey="amount" fill="#C9A227" />
                    </BarChart>
                  </ResponsiveContainer>
                </motion.div>

                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: 0.6 }}
                  className="bg-[#0A0A0A] border border-white/5 p-6"
                >
                  <h3 className="text-xl font-medium mb-6" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                    Revenue Trend
                  </h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={incomeData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                      <XAxis dataKey="name" stroke="#A1A1AA" />
                      <YAxis stroke="#A1A1AA" />
                      <Tooltip
                        contentStyle={{ backgroundColor: '#0A0A0A', border: '1px solid rgba(201,162,39,0.3)' }}
                        labelStyle={{ color: '#C9A227' }}
                      />
                      <Line type="monotone" dataKey="amount" stroke="#C9A227" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                </motion.div>
              </div>

              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.7 }}
              >
                <h2
                  className="text-2xl sm:text-3xl font-light tracking-tight mb-6"
                  style={{ fontFamily: 'Cormorant Garamond, serif' }}
                >
                  My Salons
                </h2>
                {salons.length === 0 ? (
                  <div className="bg-[#0A0A0A] border border-white/5 p-12 text-center">
                    <MapPin size={48} className="text-zinc-600 mx-auto mb-4" />
                    <p className="text-zinc-400 mb-4">No salons yet. Add your first salon to get started.</p>
                    <button
                      onClick={() => setShowSalonModal(true)}
                      className="px-6 py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors"
                    >
                      Add Your First Salon
                    </button>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {salons.map((salon, index) => (
                      <div
                        key={salon.id || index}
                        data-testid={`owner-salon-card-${index}`}
                        className="bg-[#0A0A0A] border border-white/5 hover:border-[#C9A227]/30 transition-all duration-300 p-6"
                      >
                        <h3 className="text-xl font-medium mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
                          {salon.name}
                        </h3>
                        <p className="text-sm text-zinc-400 mb-4">{salon.address}</p>
                        <button
                          onClick={() => {
                            setSelectedSalon(salon);
                            setShowServiceModal(true);
                          }}
                          data-testid={`manage-services-btn-${index}`}
                          className="w-full py-2 bg-transparent border border-[#C9A227]/50 text-[#C9A227] hover:bg-[#C9A227]/10 transition-colors text-sm"
                        >
                          Manage Services
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </motion.div>
            </>
          )}
        </div>
      </div>

      {showSalonModal && <AddSalonModal onClose={() => { setShowSalonModal(false); fetchSalons(); }} />}
      {showServiceModal && selectedSalon && (
        <ManageServicesModal
          salon={selectedSalon}
          onClose={() => {
            setShowServiceModal(false);
            setSelectedSalon(null);
          }}
        />
      )}
    </div>
  );
};

const AddSalonModal = ({ onClose }) => {
  const [name, setName] = useState('');
  const [address, setAddress] = useState('');
  const [latitude, setLatitude] = useState('');
  const [longitude, setLongitude] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleLocationSelect = (locationData) => {
    setLatitude(locationData.latitude.toString());
    setLongitude(locationData.longitude.toString());
  };
  
  const handleManualEntry = () => {
    setLatitude('');
    setLongitude('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!name.trim()) {
      setError('Please enter salon name');
      return;
    }
    
    setError('');
    setLoading(true);

    try {
      const payload = {
        name: name.trim(),
        address: address.trim() || 'Location to be updated',
        latitude: latitude ? parseFloat(latitude) : 0,
        longitude: longitude ? parseFloat(longitude) : 0,
        description: description.trim(),
      };
      
      await axios.post(
        `${BACKEND_URL}/api/salons`,
        payload,
        { withCredentials: true }
      );
      
      setSuccess(true);
      setTimeout(() => {
        onClose();
      }, 1500);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create salon. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm" onClick={onClose}>
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="bg-[#0A0A0A] border border-white/10 p-8 max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
      >
        {success ? (
          <div className="text-center py-8">
            <div className="w-20 h-20 bg-[#10B981]/20 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-10 h-10 text-[#10B981]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <h3 className="text-2xl font-light text-[#C9A227] mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
              Salon Added Successfully!
            </h3>
            <p className="text-sm text-zinc-400">Redirecting to dashboard...</p>
          </div>
        ) : (
          <>
            <h2 className="text-2xl sm:text-3xl font-light tracking-tight mb-6" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
              Add New Salon
            </h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="text-sm text-zinc-400 mb-2 block">Salon Name *</label>
                <input
                  type="text"
                  placeholder="e.g. Orvix Luxury Salon"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  data-testid="salon-name-input"
                  required
                  className="w-full px-4 py-3 bg-black border border-white/10 focus:border-[#C9A227] focus:outline-none focus:ring-1 focus:ring-[#C9A227]/50 text-white"
                />
              </div>
              
              <div>
                <label className="text-sm text-zinc-400 mb-2 block">Location (Optional)</label>
                <LocationPicker 
                  onLocationSelect={handleLocationSelect}
                  onManualEntry={handleManualEntry}
                />
              </div>
              
              <div>
                <label className="text-sm text-zinc-400 mb-2 block">Address</label>
                <input
                  type="text"
                  placeholder="Street address, city, state"
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  data-testid="salon-address-input"
                  className="w-full px-4 py-3 bg-black border border-white/10 focus:border-[#C9A227] focus:outline-none focus:ring-1 focus:ring-[#C9A227]/50 text-white"
                />
              </div>
              
              <div>
                <label className="text-sm text-zinc-400 mb-2 block">Description (Optional)</label>
                <textarea
                  placeholder="Tell customers about your salon..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  data-testid="salon-description-input"
                  rows={3}
                  className="w-full px-4 py-3 bg-black border border-white/10 focus:border-[#C9A227] focus:outline-none focus:ring-1 focus:ring-[#C9A227]/50 text-white resize-none"
                />
              </div>
              
              {error && (
                <div className="p-3 bg-red-500/10 border border-red-500/30" data-testid="salon-error">
                  <p className="text-sm text-red-400">{error}</p>
                </div>
              )}
              
              <div className="flex gap-4 pt-2">
                <button
                  type="button"
                  onClick={onClose}
                  disabled={loading}
                  className="flex-1 py-3 bg-transparent border border-white/10 text-zinc-400 hover:bg-white/5 transition-colors disabled:opacity-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  data-testid="create-salon-btn"
                  disabled={loading}
                  className="flex-1 py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
                >
                  {loading ? (
                    <>
                      <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                      </svg>
                      Creating...
                    </>
                  ) : (
                    'Create Salon'
                  )}
                </button>
              </div>
            </form>
          </>
        )}
      </motion.div>
    </div>
  );
};

const ManageServicesModal = ({ salon, onClose }) => {
  const [services, setServices] = useState([]);
  const [name, setName] = useState('');
  const [price, setPrice] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');

  useEffect(() => {
    fetchServices();
  }, []);

  const fetchServices = async () => {
    try {
      const { data } = await axios.get(`${BACKEND_URL}/api/salons/${salon.salon_id}/services`, {
        withCredentials: true,
      });
      setServices(data);
    } catch (error) {
      console.error('Error fetching services:', error);
    }
  };

  const handleAddService = async (e) => {
    e.preventDefault();
    
    if (!name.trim()) {
      setError('Please enter service name');
      return;
    }
    
    const priceNum = parseFloat(price);
    if (isNaN(priceNum) || priceNum <= 0) {
      setError('Please enter a valid price');
      return;
    }
    
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      await axios.post(
        `${BACKEND_URL}/api/salons/${salon.salon_id}/services`,
        { name: name.trim(), price: priceNum },
        { withCredentials: true }
      );
      setName('');
      setPrice('');
      setSuccess('Service added successfully!');
      setTimeout(() => setSuccess(''), 3000);
      fetchServices();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add service');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm" onClick={onClose}>
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="bg-[#0A0A0A] border border-white/10 p-8 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
      >
        <h2 className="text-2xl sm:text-3xl font-light tracking-tight mb-2" style={{ fontFamily: 'Cormorant Garamond, serif' }}>
          Manage Services
        </h2>
        <p className="text-sm text-zinc-400 mb-6">{salon.name}</p>

        <div className="mb-8">
          <h3 className="text-lg font-medium mb-4">Current Services ({services.length})</h3>
          {services.length === 0 ? (
            <div className="p-6 bg-black/50 border border-zinc-800 text-center">
              <p className="text-sm text-zinc-400">No services added yet. Add your first service below.</p>
            </div>
          ) : (
            <div className="space-y-2">
              {services.map((service) => (
                <div
                  key={service.id}
                  data-testid={`service-item-${service.id}`}
                  className="flex items-center justify-between p-4 bg-black/50 border border-white/5 hover:border-[#C9A227]/30 transition-colors"
                >
                  <span className="text-white">{service.name}</span>
                  <span className="text-[#C9A227] font-medium">₹{service.price}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="border-t border-white/10 pt-6">
          <h3 className="text-lg font-medium mb-4">Add New Service</h3>
          <form onSubmit={handleAddService} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-zinc-400 mb-2 block">Service Name *</label>
                <input
                  type="text"
                  placeholder="e.g., Haircut, Beard Trim"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  data-testid="service-name-input"
                  required
                  className="w-full px-4 py-3 bg-black border border-white/10 focus:border-[#C9A227] focus:outline-none focus:ring-1 focus:ring-[#C9A227]/50 text-white"
                />
              </div>
              <div>
                <label className="text-sm text-zinc-400 mb-2 block">Price (₹) *</label>
                <input
                  type="number"
                  step="1"
                  min="1"
                  placeholder="e.g., 150"
                  value={price}
                  onChange={(e) => setPrice(e.target.value)}
                  data-testid="service-price-input"
                  required
                  className="w-full px-4 py-3 bg-black border border-white/10 focus:border-[#C9A227] focus:outline-none focus:ring-1 focus:ring-[#C9A227]/50 text-white"
                />
              </div>
            </div>
            
            {error && (
              <div className="p-3 bg-red-500/10 border border-red-500/30" data-testid="service-error">
                <p className="text-sm text-red-400">{error}</p>
              </div>
            )}
            
            {success && (
              <div className="p-3 bg-[#10B981]/10 border border-[#10B981]/30">
                <p className="text-sm text-[#10B981]">{success}</p>
              </div>
            )}
            
            <button
              type="submit"
              data-testid="add-service-btn"
              disabled={loading}
              className="w-full py-3 bg-[#C9A227] text-black font-medium hover:bg-[#E5BE42] transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Adding...
                </>
              ) : (
                'Add Service'
              )}
            </button>
          </form>
        </div>

        <button
          onClick={onClose}
          className="w-full mt-6 py-3 bg-transparent border border-white/10 text-zinc-400 hover:bg-white/5 transition-colors"
        >
          Close
        </button>
      </motion.div>
    </div>
  );
};