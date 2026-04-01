import React, { useState } from 'react';
import { MapPin, Loader, CheckCircle } from 'lucide-react';

export const LocationPicker = ({ onLocationSelect, onManualEntry }) => {
  const [loading, setLoading] = useState(false);
  const [location, setLocation] = useState(null);
  const [error, setError] = useState('');
  const [showManualInput, setShowManualInput] = useState(false);
  const [manualLat, setManualLat] = useState('');
  const [manualLng, setManualLng] = useState('');

  const detectLocation = () => {
    setLoading(true);
    setError('');

    if (!navigator.geolocation) {
      setError('Geolocation not supported. Please enter location manually.');
      setShowManualInput(true);
      setLoading(false);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const lat = position.coords.latitude;
        const lng = position.coords.longitude;
        
        setLocation({ lat, lng });
        
        onLocationSelect({
          latitude: lat,
          longitude: lng,
        });
        
        setLoading(false);
      },
      (error) => {
        setError('Unable to detect location. You can enter it manually or skip.');
        setShowManualInput(true);
        setLoading(false);
      }
    );
  };

  const handleManualSubmit = () => {
    const lat = parseFloat(manualLat);
    const lng = parseFloat(manualLng);
    
    if (isNaN(lat) || isNaN(lng)) {
      setError('Please enter valid coordinates');
      return;
    }
    
    if (lat < -90 || lat > 90 || lng < -180 || lng > 180) {
      setError('Invalid coordinates. Lat: -90 to 90, Lng: -180 to 180');
      return;
    }
    
    setLocation({ lat, lng });
    onLocationSelect({ latitude: lat, longitude: lng });
    setError('');
  };

  return (
    <div className="space-y-4">
      {!location && (
        <>
          <button
            type="button"
            onClick={detectLocation}
            disabled={loading}
            data-testid="detect-location-btn"
            className="w-full py-3 bg-[#C9A227]/10 border border-[#C9A227]/30 text-[#C9A227] hover:bg-[#C9A227]/20 transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {loading ? (
              <>
                <Loader size={18} className="animate-spin" />
                Detecting Location...
              </>
            ) : (
              <>
                <MapPin size={18} />
                Auto-Detect My Location
              </>
            )}
          </button>

          {(error || showManualInput) && (
            <div className="space-y-3">
              {error && <p className="text-sm text-zinc-400" data-testid="location-error">{error}</p>}
              
              <div className="pt-2 border-t border-zinc-800">
                <p className="text-xs text-zinc-500 mb-3">Or enter location manually:</p>
                <div className="grid grid-cols-2 gap-3">
                  <input
                    type="number"
                    step="any"
                    placeholder="Latitude"
                    value={manualLat}
                    onChange={(e) => setManualLat(e.target.value)}
                    data-testid="manual-lat-input"
                    className="w-full px-3 py-2 bg-[#0A0A0A] border border-zinc-800 focus:border-[#C9A227] focus:outline-none text-white text-sm"
                  />
                  <input
                    type="number"
                    step="any"
                    placeholder="Longitude"
                    value={manualLng}
                    onChange={(e) => setManualLng(e.target.value)}
                    data-testid="manual-lng-input"
                    className="w-full px-3 py-2 bg-[#0A0A0A] border border-zinc-800 focus:border-[#C9A227] focus:outline-none text-white text-sm"
                  />
                </div>
                <button
                  type="button"
                  onClick={handleManualSubmit}
                  data-testid="manual-submit-btn"
                  className="w-full mt-2 py-2 bg-transparent border border-zinc-800 text-zinc-400 hover:border-[#C9A227] hover:text-[#C9A227] transition-colors text-sm"
                >
                  Set Location
                </button>
              </div>
            </div>
          )}
        </>
      )}

      {location && (
        <div className="p-4 bg-[#0A0A0A] border border-[#C9A227]/30">
          <div className="flex items-center gap-2 mb-2">
            <CheckCircle size={16} className="text-[#10B981]" />
            <p className="text-xs text-[#10B981]">Location Set</p>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-zinc-500">Latitude:</span>
              <span className="text-white ml-2">{location.lat.toFixed(6)}</span>
            </div>
            <div>
              <span className="text-zinc-500">Longitude:</span>
              <span className="text-white ml-2">{location.lng.toFixed(6)}</span>
            </div>
          </div>
          <button
            type="button"
            onClick={() => {
              setLocation(null);
              setManualLat('');
              setManualLng('');
              setShowManualInput(false);
              onManualEntry && onManualEntry();
            }}
            className="text-xs text-zinc-500 hover:text-[#C9A227] mt-2"
          >
            Change Location
          </button>
        </div>
      )}
      
      <p className="text-xs text-zinc-600">
        Location helps customers find your salon. You can add it now or skip and add later.
      </p>
    </div>
  );
};
