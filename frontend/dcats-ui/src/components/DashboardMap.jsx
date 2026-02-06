import React, { useEffect, useRef, useState, useMemo } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// This component handles Leaflet map with proper cleanup to prevent
// "Map container is being reused by another instance" error

const DashboardMap = ({ geoData = [], darkMode, navigate }) => {
  const mapContainerRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const markersRef = useRef([]);
  const [isReady, setIsReady] = useState(false);
  const geoDataRef = useRef(geoData);

  // Update geoData ref without causing re-renders
  useEffect(() => {
    geoDataRef.current = geoData;
  }, [geoData]);

  // Store navigate in a ref to avoid dependency issues
  const navigateRef = useRef(navigate);
  useEffect(() => {
    navigateRef.current = navigate;
  }, [navigate]);

  // Initialize map once on mount, recreate only on darkMode change
  useEffect(() => {
    let isMounted = true;

    const initMap = async () => {
      // Fix default marker icons
      // Fix default marker icons using reliable CDNs
      delete L.Icon.Default.prototype._getIconUrl;
      L.Icon.Default.mergeOptions({
        iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
        iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
        shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
      });


      if (!isMounted || !mapContainerRef.current) return;

      // Destroy existing map if any
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }

      // Create new map instance
      const map = L.map(mapContainerRef.current, {
        center: [20, 0],
        zoom: 2,
        zoomControl: true,
      });

      // Add tile layer
      L.tileLayer(
        darkMode
          ? 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'
          : 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
        {
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
          maxZoom: 19,
        }
      ).addTo(map);

      mapInstanceRef.current = map;
      setIsReady(true);

      // Force a resize after mount
      setTimeout(() => {
        if (mapInstanceRef.current) {
          mapInstanceRef.current.invalidateSize();
        }
      }, 100);
    };

    initMap();

    // Cleanup function
    return () => {
      isMounted = false;

      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, [darkMode]); // Only reinit map when darkMode changes

  // Update markers when geoData changes (don't recreate entire map)
  useEffect(() => {
    if (!mapInstanceRef.current || !isReady) return;

    const updateMarkers = async () => {
      // Clear existing markers (keep map and tiles)
      mapInstanceRef.current.eachLayer((layer) => {
        if (layer instanceof L.Marker) {
          mapInstanceRef.current.removeLayer(layer);
        }
      });

      const bounds = L.latLngBounds();

      // Add markers for geo data
      geoDataRef.current.forEach((geo) => {
        const lat = geo.gps_latitude || geo.lat || geo.GPSLatitude;
        const lng = geo.gps_longitude || geo.lng || geo.GPSLongitude;

        if (lat && lng) {
          const marker = L.marker([lat, lng]).addTo(mapInstanceRef.current);

          // Create popup container element (CSP-safe approach - no inline handlers)
          const popupContainer = document.createElement('div');
          popupContainer.style.cssText = 'padding: 5px; min-width: 200px;';

          // Title
          const title = document.createElement('strong');
          title.style.cssText = 'color: #06B6D4; font-size: 1rem;';
          title.textContent = geo.scanTitle || geo.fileName || 'Unknown';
          popupContainer.appendChild(title);

          // Address (if available)
          if (geo.address) {
            const addressP = document.createElement('p');
            addressP.style.cssText = 'margin: 5px 0; font-size: 0.75rem; color: #64748B;';
            addressP.textContent = `📍 ${geo.address}`;
            popupContainer.appendChild(addressP);
          }

          // Coordinates
          const coordsP = document.createElement('p');
          coordsP.style.cssText = 'margin: 5px 0; font-size: 0.7rem; color: #64748B;';
          coordsP.innerHTML = `<strong>Coordinates:</strong> ${(Number(geo.lat) || 0).toFixed(4)}, ${(Number(geo.lng) || 0).toFixed(4)}${geo.altitude ? ` • Alt: ${(Number(geo.altitude) || 0).toFixed(0)}m` : ''}`;
          popupContainer.appendChild(coordsP);

          // Source info
          const sourceP = document.createElement('p');
          sourceP.style.cssText = 'margin: 5px 0; font-size: 0.7rem; color: #64748B;';
          sourceP.innerHTML = `<strong>Source:</strong> ${geo.source || 'UNKNOWN'}${geo.ip ? ` • IP: ${geo.ip}` : ''}`;
          popupContainer.appendChild(sourceP);

          // Status
          const statusP = document.createElement('p');
          statusP.style.cssText = 'margin: 5px 0; font-size: 0.8rem; color: #64748B;';
          const statusColor = geo.status === 'AI_GENERATED' ? '#EF4444' : '#10B981';
          statusP.innerHTML = `<span style="font-weight: 800;">Status:</span> <span style="color: ${statusColor};">${geo.status}</span>`;
          popupContainer.appendChild(statusP);

          // Open Report button (CSP-safe - using addEventListener)
          const openReportBtn = document.createElement('button');
          openReportBtn.style.cssText = 'width: 100%; padding: 6px; background: #06B6D4; color: white; border: none; border-radius: 8px; font-size: 0.7rem; font-weight: 800; cursor: pointer; margin-top: 8px;';
          openReportBtn.textContent = '📄 Open Report';
          openReportBtn.addEventListener('click', () => {
            if (navigateRef.current) navigateRef.current(`/reports?id=${geo.id}`);
          });
          popupContainer.appendChild(openReportBtn);

          // View Map button (CSP-safe - using addEventListener)
          const viewMapBtn = document.createElement('button');
          viewMapBtn.style.cssText = 'width: 100%; padding: 6px; background: rgba(6, 182, 212, 0.1); color: #06B6D4; border: 1px solid rgba(6, 182, 212, 0.4); border-radius: 8px; font-size: 0.7rem; font-weight: 800; cursor: pointer; margin-top: 5px;';
          viewMapBtn.textContent = '🗺️ View Map';
          viewMapBtn.addEventListener('click', () => {
            if (navigateRef.current) navigateRef.current(`/reports?id=${geo.id}&viewMap=true`);
          });
          popupContainer.appendChild(viewMapBtn);

          marker.bindPopup(popupContainer);

          // Extend bounds
          bounds.extend([lat, lng]);
        }
      });

      // Fit map to bounds if we have data
      if (bounds.isValid()) {
        mapInstanceRef.current.fitBounds(bounds, { padding: [50, 50], maxZoom: 12 });
      }

      mapInstanceRef.current = map;
      setIsReady(true);

      // Force a resize after mount
      setTimeout(() => {
        if (mapInstanceRef.current) {
          mapInstanceRef.current.invalidateSize();
        }
      }, 100);
    };

    initMap();

    // Cleanup function
    return () => {
      isMounted = false;

      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, [darkMode]); // Only recreate map when darkMode changes, use ref for geoData

  return (
    <div
      ref={mapContainerRef}
      style={{
        height: '400px',
        width: '100%',
        background: '#0F172A',
        position: 'relative',
      }}
    >
      {!isReady && (
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: '#0F172A',
          }}
        >
          <span style={{ color: '#64748B' }}>Loading map...</span>
        </div>
      )}
    </div>
  );
};

export default DashboardMap;
