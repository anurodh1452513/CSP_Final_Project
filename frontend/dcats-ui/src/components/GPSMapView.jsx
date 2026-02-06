import React from 'react';

const GPSMapView = ({ lat, lng, darkMode, borderColor = 'rgba(255, 255, 255, 0.1)' }) => {
    if (!lat || !lng) return null;

    // Zoom bounding box for OSM
    const zoom = 0.01;
    const min_lon = lng - zoom;
    const max_lon = lng + zoom;
    const min_lat = lat - zoom;
    const max_lat = lat + zoom;

    const mapUrl = `https://www.openstreetmap.org/export/embed.html?bbox=${min_lon},${min_lat},${max_lon},${max_lat}&layer=mapnik&marker=${lat},${lng}`;

    return (
        <div style={{ marginTop: '1.5rem', borderRadius: '16px', overflow: 'hidden', border: `1px solid ${borderColor}`, position: 'relative' }}>
            <div style={{ height: '300px', width: '100%' }}>
                <iframe
                    width="100%"
                    height="100%"
                    frameBorder="0"
                    scrolling="no"
                    marginHeight="0"
                    marginWidth="0"
                    src={mapUrl}
                    style={{ filter: darkMode ? 'invert(90%) hue-rotate(180deg)' : 'none' }}
                    title="GPS Map"
                ></iframe>
            </div>
            <div style={{
                background: darkMode ? 'rgba(15, 23, 42, 0.9)' : 'rgba(255,255,255,0.9)',
                padding: '0.75rem 1rem',
                position: 'absolute',
                bottom: 0,
                left: 0,
                right: 0,
                borderTop: `1px solid ${borderColor}`,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                backdropFilter: 'blur(10px)'
            }}>
                <div style={{ display: 'flex', flexDirection: 'column' }}>
                    <span style={{ fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.05em', color: darkMode ? '#94A3B8' : '#64748B', textTransform: 'uppercase' }}>
                        COORDINATES
                    </span>
                    <span style={{ fontFamily: 'monospace', fontSize: '0.9rem', color: darkMode ? '#fff' : '#000', fontWeight: 600 }}>
                        {lat.toFixed(6)}, {lng.toFixed(6)}
                    </span>
                </div>
                <a
                    href={`https://www.openstreetmap.org/?mlat=${lat}&mlon=${lng}#map=16/${lat}/${lng}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{
                        background: '#3B82F6',
                        color: 'white',
                        padding: '6px 12px',
                        borderRadius: '6px',
                        textDecoration: 'none',
                        fontSize: '0.8rem',
                        fontWeight: 600,
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px'
                    }}
                >
                    Open Map ↗
                </a>
            </div>
        </div>
    );
};

export default GPSMapView;
