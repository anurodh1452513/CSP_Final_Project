import React, { useState } from 'react';

const MetadataTable = ({ metadata, title, icon, color = '#14B8A6', showInternal = false, collapsible = false }) => {
    const [isExpanded, setIsExpanded] = useState(!collapsible);

    if (!metadata || Object.keys(metadata).length === 0) return null;

    // Filter out STRICTLY internal keys. Allow forensic keys (has_bayer_pattern, etc.) to show.
    const internalKeys = ['id', 'user_id', 'scan_type', 'verdict', 'ai_score', 'confidence', 'scan_date', 'status'];

    const entries = Object.entries(metadata)
        .filter(([key]) => {
            if (showInternal) return true;
            // Only filter out specific internal keys and huge objects if needed (but user wants raw dump equivalent)
            return !internalKeys.includes(key);
        });

    if (entries.length === 0) return null;

    const renderValue = (value) => {
        if (value === null || value === undefined) return 'N/A';
        if (typeof value === 'boolean') return value ? '✅ TRUE' : '❌ FALSE';
        if (typeof value === 'object') {
            try {
                const str = JSON.stringify(value);
                if (str.length < 100) return str.replace(/[{}"[\]]/g, ' ').trim();
                return <pre style={{ margin: 0, fontSize: '0.8rem', overflow: 'auto', maxHeight: '200px' }}>{JSON.stringify(value, null, 2)}</pre>;
            } catch (e) {
                return '[Complex Data]';
            }
        }
        return String(value);
    };

    // Summary generation for collapsed state
    const summary = (() => {
        const count = entries.length;
        const hasGPS = entries.some(([k]) => k.toLowerCase().includes('gps'));
        const mp = entries.find(([k]) => k.toLowerCase().includes('megapixels'))?.[1];
        const parts = [`${count} Fields`];
        if (hasGPS) parts.push('GPS Available');
        if (mp) parts.push(`${parseFloat(mp).toFixed(2)} MP`);
        return parts.join(' • ');
    })();

    return (
        <div className="metadata-table-card" style={{
            background: 'var(--card-bg)',
            borderRadius: '24px',
            padding: '2.5rem',
            marginBottom: '3rem',
            border: '1px solid var(--border-color)',
            boxShadow: 'var(--shadow-md)',
            backdropFilter: 'blur(10px)'
        }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: isExpanded ? '2rem' : '0' }}>
                <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: color, margin: 0, display: 'flex', alignItems: 'center', gap: '10px', flex: 1 }}>
                    {icon} {title}
                    {collapsible && !isExpanded && (
                        <span style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', fontWeight: 500, marginLeft: '1rem', textTransform: 'none', letterSpacing: 'normal' }}>
                            — {summary}
                        </span>
                    )}
                </h3>
                {collapsible && (
                    <button
                        onClick={() => setIsExpanded(!isExpanded)}
                        style={{
                            background: isExpanded ? 'rgba(255,255,255,0.05)' : color,
                            color: isExpanded ? 'var(--text-primary)' : '#000',
                            border: isExpanded ? '1px solid var(--border-color)' : 'none',
                            padding: '8px 16px',
                            borderRadius: '8px',
                            fontWeight: 700,
                            cursor: 'pointer',
                            fontSize: '0.8rem',
                            transition: 'all 0.2s ease',
                            textTransform: 'uppercase'
                        }}
                    >
                        {isExpanded ? '▲ COLLAPSE' : '▼ VIEW FULL'}
                    </button>
                )}
            </div>

            {isExpanded && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '1.25rem' }}>
                    {entries.map(([key, value]) => (
                        <div key={key} style={{
                            padding: '1.25rem',
                            background: 'rgba(255,255,255,0.03)',
                            borderRadius: '16px',
                            borderLeft: `5px solid ${color}`,
                            transition: 'all 0.3s ease',
                            display: 'flex',
                            flexDirection: 'column',
                            justifyContent: 'center'
                        }}>
                            <div style={{ fontSize: '0.75rem', fontWeight: 900, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '8px' }}>
                                {key.replace(/_/g, ' ').replace(/([A-Z])/g, ' $1').trim()}
                            </div>
                            <div style={{
                                fontSize: '1rem',
                                fontWeight: 700,
                                color: 'var(--text-primary)',
                                wordBreak: 'break-all',
                                lineHeight: 1.5,
                                fontFamily: (key.toLowerCase().includes('hash') || key.toLowerCase().includes('md5') || key.toLowerCase().includes('sha')) ? 'monospace' : 'inherit'
                            }}>
                                {renderValue(value)}
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default MetadataTable;
