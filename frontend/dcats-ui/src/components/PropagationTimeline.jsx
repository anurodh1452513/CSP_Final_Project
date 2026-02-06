import React from 'react';
import { Instagram, Twitter, Facebook, YouTube, Public, AccountCircle, TrendingUp } from '@mui/icons-material';

const PropagationTimeline = ({ propagationData }) => {
    const getPlatformIcon = (platform) => {
        const platformLower = platform?.toLowerCase() || '';

        if (platformLower.includes('instagram')) return <Instagram />;
        if (platformLower.includes('twitter') || platformLower.includes('x.com')) return <Twitter />;
        if (platformLower.includes('facebook')) return <Facebook />;
        if (platformLower.includes('youtube')) return <YouTube />;
        return <Public />;
    };

    const getPlatformColor = (platform) => {
        const platformLower = platform?.toLowerCase() || '';

        if (platformLower.includes('instagram')) return '#E4405F';
        if (platformLower.includes('twitter') || platformLower.includes('x.com')) return '#1DA1F2';
        if (platformLower.includes('facebook')) return '#4267B2';
        if (platformLower.includes('youtube')) return '#FF0000';
        if (platformLower.includes('tiktok')) return '#000000';
        return '#6B7280';
    };

    // PPO-2.0 Binary Verdict System: Only AUTHENTIC (green) or AI_GENERATED (red)
    const getStatusColor = (status) => {
        // Only AUTHENTIC gets green, everything else defaults to red per PPO-2.0
        if (status === 'AUTHENTIC') {
            return '#10B981';  // Green
        }
        return '#EF4444';  // Red (AI_GENERATED or unknown)
    };

    const formatTimestamp = (timestamp) => {
        try {
            const date = new Date(timestamp);
            return date.toLocaleString('en-US', {
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        } catch {
            return timestamp;
        }
    };

    if (!propagationData || !propagationData.events || propagationData.events.length === 0) {
        return (
            <div style={{ padding: '2rem', textAlign: 'center', background: 'rgba(255,255,255,0.05)', borderRadius: '12px' }}>
                <TrendingUp style={{ fontSize: '3rem', opacity: 0.3, marginBottom: '1rem' }} />
                <p style={{ color: '#9CA3AF', margin: 0 }}>No propagation data available</p>
            </div>
        );
    }

    return (
        <div style={{ padding: '1rem 0' }}>
            <div style={{ position: 'relative' }}>
                {/* Timeline line */}
                <div style={{
                    position: 'absolute',
                    left: '24px',
                    top: 0,
                    bottom: 0,
                    width: '2px',
                    background: 'linear-gradient(to bottom, rgba(99, 102, 241, 0.5), rgba(139, 92, 246, 0.5))',
                }} />

                {propagationData.events.map((event, index) => (
                    <div key={index} style={{
                        position: 'relative',
                        paddingLeft: '60px',
                        paddingBottom: index < propagationData.events.length - 1 ? '2rem' : 0
                    }}>
                        {/* Timeline dot */}
                        <div style={{
                            position: 'absolute',
                            left: '12px',
                            top: '8px',
                            width: '26px',
                            height: '26px',
                            borderRadius: '50%',
                            background: getPlatformColor(event.platform),
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            boxShadow: `0 0 20px ${getPlatformColor(event.platform)}80`,
                            zIndex: 1
                        }}>
                            <div style={{ color: 'white', fontSize: '14px', display: 'flex' }}>
                                {getPlatformIcon(event.platform)}
                            </div>
                        </div>

                        {/* Event card */}
                        <div style={{
                            background: 'rgba(255,255,255,0.05)',
                            borderRadius: '12px',
                            padding: '1rem',
                            borderLeft: `4px solid ${getPlatformColor(event.platform)}`,
                            backdropFilter: 'blur(10px)'
                        }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
                                <div>
                                    <h4 style={{ margin: 0, fontSize: '0.95rem', fontWeight: 'bold' }}>
                                        {event.platform}
                                    </h4>
                                    <p style={{
                                        margin: '4px 0 0',
                                        fontSize: '0.8rem',
                                        color: '#9CA3AF',
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '4px'
                                    }}>
                                        <AccountCircle style={{ fontSize: '14px' }} />
                                        {event.account || 'Unknown User'}
                                    </p>
                                </div>
                                <span style={{ fontSize: '0.75rem', color: '#9CA3AF' }}>
                                    {formatTimestamp(event.timestamp)}
                                </span>
                            </div>

                            <div style={{ display: 'flex', gap: '8px', marginTop: '0.75rem' }}>
                                <span style={{
                                    padding: '4px 12px',
                                    borderRadius: '12px',
                                    fontSize: '0.7rem',
                                    fontWeight: 'bold',
                                    background: getStatusColor(event.status),
                                    color: 'white'
                                }}>
                                    {event.status || 'PENDING'}
                                </span>

                                {event.ai_score !== undefined && (
                                    <span style={{
                                        padding: '4px 12px',
                                        borderRadius: '12px',
                                        fontSize: '0.7rem',
                                        fontWeight: 'bold',
                                        background: event.ai_score > 0.7 ? '#EF4444' : event.ai_score > 0.4 ? '#F59E0B' : '#10B981',
                                        color: 'white'
                                    }}>
                                        AI: {(event.ai_score * 100).toFixed(0)}%
                                    </span>
                                )}
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default PropagationTimeline;
