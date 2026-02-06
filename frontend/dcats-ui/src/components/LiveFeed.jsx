import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Box, Typography } from '@mui/material';
import {
    Radar,
    SettingsInputAntenna,
    Security,
    Hub,
    Circle
} from '@mui/icons-material';

const FEED_TYPES = {
    SCAN: { icon: <Radar />, color: '#3B82F6', label: 'Scan Initialization' },
    CASE: { icon: <Hub />, color: '#8B5CF6', label: 'Case Update' },
    SYSTEM: { icon: <Security />, color: '#10B981', label: 'Sentinel Check' },
    ALERT: { icon: <SettingsInputAntenna />, color: '#EF4444', label: 'High Alert' }
};

const LiveFeed = ({ externalEvents = [] }) => {
    const [events, setEvents] = useState([]);
    const prevExternalEventsRef = useRef(null);

    useEffect(() => {
        // Simulated background noise events
        const systemEvents = [
            { type: 'SYSTEM', msg: 'ExifTool modules synchronized.', id: 's1' },
            { type: 'SYSTEM', msg: 'Sentinel protocol heartbeat OK.', id: 's2' },
            { type: 'SYSTEM', msg: 'Database optimization routine completed.', id: 's3' }
        ];

        // Only update on initial mount or when externalEvents actually changes
        const externalEventsJSON = JSON.stringify(externalEvents);
        if (prevExternalEventsRef.current !== externalEventsJSON) {
            prevExternalEventsRef.current = externalEventsJSON;
            
            // Merge initial external events
            const initialEvents = [...externalEvents, ...systemEvents].slice(0, 5).map(e => ({
                ...e,
                timestamp: e.timestamp || new Date().toLocaleTimeString(),
                id: e.id || Math.random()
            }));
            setEvents(initialEvents);
        }

        const interval = setInterval(() => {
            if (document.visibilityState !== 'visible') return;

            const randomSystemEvent = {
                ...systemEvents[Math.floor(Math.random() * systemEvents.length)],
                id: Date.now() + Math.random(),
                timestamp: new Date().toLocaleTimeString()
            };

            setEvents(prev => {
                const combined = [randomSystemEvent, ...prev];
                // Keep max 5 and ensure uniqueness
                const unique = [];
                const msgs = new Set();
                for (const event of combined) {
                    if (!msgs.has(event.msg)) {
                        unique.push(event);
                        msgs.add(event.msg);
                    }
                    if (unique.length >= 5) break;
                }
                return unique;
            });
        }, 8000);

        return () => clearInterval(interval);
    }, [externalEvents]);

    return (
        <Box sx={{
            background: 'rgba(2, 12, 27, 0.6)',
            backdropFilter: 'blur(10px)',
            borderRadius: '16px',
            border: '1px solid rgba(0, 243, 255, 0.2)',
            padding: '1.5rem',
            height: '350px',
            overflow: 'hidden',
            position: 'relative'
        }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="overline" sx={{ color: '#00f3ff', fontWeight: 600, letterSpacing: '0.05em' }}>
                    Live Activity Stream
                </Typography>
                <motion.div
                    animate={{ opacity: [0.4, 1, 0.4] }}
                    transition={{ duration: 1.5, repeat: Infinity }}
                >
                    <Circle sx={{ color: '#10B981', fontSize: 10 }} />
                </motion.div>
            </Box>

            <Box sx={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <AnimatePresence>
                    {events.map((event) => (
                        <motion.div
                            key={event.id}
                            initial={{ x: -20, opacity: 0 }}
                            animate={{ x: 0, opacity: 1 }}
                            exit={{ x: 20, opacity: 0 }}
                            style={{
                                display: 'flex',
                                gap: '1rem',
                                padding: '0.75rem',
                                background: 'rgba(255, 255, 255, 0.03)',
                                borderRadius: '8px',
                                borderLeft: `3px solid ${FEED_TYPES[event.type].color}`
                            }}
                        >
                            <Box sx={{ color: FEED_TYPES[event.type].color, mt: 0.5 }}>
                                {React.cloneElement(FEED_TYPES[event.type].icon, { sx: { fontSize: 18 } })}
                            </Box>
                            <Box sx={{ flex: 1 }}>
                                <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                                    <Typography variant="caption" sx={{ color: FEED_TYPES[event.type].color, fontWeight: 700 }}>
                                        {FEED_TYPES[event.type].label}
                                    </Typography>
                                    <Typography variant="caption" sx={{ color: 'rgba(168, 178, 209, 0.5)' }}>
                                        {event.timestamp}
                                    </Typography>
                                </Box>
                                <Typography variant="body2" sx={{ color: '#e6f1ff', fontSize: '0.8rem', mt: 0.2 }}>
                                    {event.msg}
                                </Typography>
                            </Box>
                        </motion.div>
                    ))}
                </AnimatePresence>
            </Box>

            {/* Grid Pattern Overlay */}
            <Box sx={{
                position: 'absolute',
                inset: 0,
                zIndex: -1,
                opacity: 0.1,
                backgroundImage: 'radial-gradient(#00f3ff 0.5px, transparent 0.5px)',
                backgroundSize: '10px 10px'
            }} />
        </Box>
    );
};

export default LiveFeed;
