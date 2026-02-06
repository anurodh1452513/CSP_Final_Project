import React from 'react';
import { Box, CircularProgress, Typography } from '@mui/material';
import { motion } from 'framer-motion';

const LoadingSpinner = ({ message = "Initialising Forensic Modules...", fullScreen = true }) => {
  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        height: fullScreen ? '100vh' : '400px',
        width: '100%',
        background: fullScreen ? 'radial-gradient(circle at center, #020C1B 0%, #000000 100%)' : 'transparent',
        position: fullScreen ? 'fixed' : 'relative',
        top: 0,
        left: 0,
        zIndex: fullScreen ? 9999 : 1,
      }}
    >
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
      >
        <Box sx={{ position: 'relative', display: 'inline-flex' }}>
          <CircularProgress
            size={80}
            thickness={2}
            sx={{
              color: '#00F3FF', // Cyan Neon
              filter: 'drop-shadow(0 0 10px rgba(0, 243, 255, 0.5))',
            }}
          />
          <CircularProgress
            variant="determinate"
            value={100}
            size={80}
            thickness={2}
            sx={{
              color: 'rgba(0, 243, 255, 0.1)',
              position: 'absolute',
              left: 0,
            }}
          />
        </Box>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3, duration: 0.5 }}
      >
        <Typography
          variant="h6"
          sx={{
            mt: 3,
            color: '#E6F1FF',
            fontFamily: "'Inter', sans-serif",
            letterSpacing: '0.1em',
            textTransform: 'uppercase',
            textAlign: 'center',
          }}
        >
          {message}
        </Typography>
      </motion.div>

      <Box
        sx={{
          mt: 2,
          width: '200px',
          height: '2px',
          background: 'rgba(0, 243, 255, 0.2)',
          position: 'relative',
          overflow: 'hidden',
          borderRadius: 1,
        }}
      >
        <motion.div
          animate={{
            left: ['-100%', '100%'],
          }}
          transition={{
            repeat: Infinity,
            duration: 1.5,
            ease: "easeInOut",
          }}
          style={{
            position: 'absolute',
            width: '50%',
            height: '100%',
            background: 'linear-gradient(90deg, transparent, #00F3FF, transparent)',
          }}
        />
      </Box>
    </Box>
  );
};

export default LoadingSpinner;
