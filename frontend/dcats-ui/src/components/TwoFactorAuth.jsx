import React, { useState } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { toast } from 'react-toastify';
import { motion } from 'framer-motion';
import { setup2FA, verify2FA } from '../services/api';

/**
 * Two-Factor Authentication Component
 * Used for USER and INVESTIGATOR roles
 */
const TwoFactorAuth = ({ user, onSuccess, onCancel, darkMode = false }) => {
    const [step, setStep] = useState('setup'); // 'setup' or 'verify'
    const [code, setCode] = useState('');
    const [secret, setSecret] = useState('');
    const [backupCodes, setBackupCodes] = useState([]);
    const [loading, setLoading] = useState(false);

    // Generate secret and QR code on mount
    React.useEffect(() => {
        generateSecret();
    }, []);

    const generateSecret = async () => {
        setLoading(true);
        try {
            const response = await setup2FA();
            setSecret(response.data.secret);
            // If backend provides a base64 QR, we can use it, but keeping the SVG for flexibility
        } catch (error) {
            toast.error('Failed to initialize 2FA setup');
        } finally {
            setLoading(false);
        }
    };

    const generateBackupCodes = () => {
        // Generate 8 backup codes
        const codes = Array.from({ length: 8 }, () => {
            const part1 = Math.random().toString(36).substring(2, 6).toUpperCase();
            const part2 = Math.random().toString(36).substring(2, 6).toUpperCase();
            return `${part1}-${part2}`;
        });
        setBackupCodes(codes);
    };

    const handleVerify = async () => {
        if (code.length !== 6) {
            toast.error('Please enter a 6-digit code');
            return;
        }

        setLoading(true);
        try {
            await verify2FA(code);
            // Generate backup codes after successful verification (keeping simulated for now as backend doesn't have it yet)
            generateBackupCodes();
            setStep('backup');
            toast.success('2FA enabled successfully!');
        } catch (error) {
            toast.error(error.response?.data?.error || 'Invalid code. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleComplete = () => {
        onSuccess({ secret, backupCodes });
    };

    const downloadBackupCodes = () => {
        const content = `DCATS Two-Factor Authentication Backup Codes
User: ${user.email}
Generated: ${new Date().toLocaleString()}

IMPORTANT: Store these codes in a safe place. Each code can only be used once.

${backupCodes.map((code, i) => `${i + 1}. ${code}`).join('\n')}

If you lose access to your authenticator app, you can use these codes to login.
`;

        const blob = new Blob([content], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `dcats_backup_codes_${user.email}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        toast.success('Backup codes downloaded');
    };

    const otpAuthUrl = `otpauth://totp/DCATS:${user.email}?secret=${secret}&issuer=DCATS`;

    return (
        <div style={{
            position: 'fixed',
            top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.8)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 2000,
            backdropFilter: 'blur(8px)'
        }}>
            <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                style={{
                    background: darkMode ? '#0F172A' : 'white',
                    borderRadius: '24px',
                    padding: '3rem',
                    maxWidth: '600px',
                    width: '90%',
                    maxHeight: '90vh',
                    overflowY: 'auto',
                    boxShadow: '0 25px 50px rgba(0,0,0,0.5)',
                    border: darkMode ? '1px solid rgba(0, 243, 255, 0.2)' : '1px solid #E2E8F0'
                }}
            >
                {step === 'setup' && (
                    <>
                        <h2 style={{
                            margin: '0 0 1rem',
                            fontSize: '1.8rem',
                            fontWeight: 700,
                            color: darkMode ? '#00F3FF' : '#1E293B',
                            textAlign: 'center'
                        }}>
                            🔐 Enable Two-Factor Authentication
                        </h2>
                        <p style={{
                            margin: '0 0 2rem',
                            color: darkMode ? '#94A3B8' : '#64748B',
                            textAlign: 'center',
                            fontSize: '0.95rem'
                        }}>
                            Scan the QR code with your authenticator app (Google Authenticator, Authy, etc.)
                        </p>

                        <div style={{
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            gap: '2rem'
                        }}>
                            {/* QR Code */}
                            <div style={{
                                padding: '2rem',
                                background: 'white',
                                borderRadius: '16px',
                                boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                            }}>
                                <QRCodeSVG value={otpAuthUrl} size={200} />
                            </div>

                            {/* Manual Entry */}
                            <div style={{
                                width: '100%',
                                padding: '1.5rem',
                                background: darkMode ? 'rgba(255,255,255,0.05)' : '#F8FAFC',
                                borderRadius: '12px',
                                border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0'
                            }}>
                                <p style={{
                                    margin: '0 0 0.5rem',
                                    fontSize: '0.75rem',
                                    fontWeight: 800,
                                    color: darkMode ? '#00F3FF' : '#64748B',
                                    textTransform: 'uppercase',
                                    letterSpacing: '0.05em'
                                }}>
                                    Or enter manually:
                                </p>
                                <p style={{
                                    margin: 0,
                                    fontFamily: 'monospace',
                                    fontSize: '0.9rem',
                                    color: darkMode ? '#E6F1FF' : '#1E293B',
                                    wordBreak: 'break-all',
                                    fontWeight: 600
                                }}>
                                    {secret}
                                </p>
                            </div>

                            {/* Verification Code Input */}
                            <div style={{ width: '100%' }}>
                                <label style={{
                                    display: 'block',
                                    marginBottom: '0.5rem',
                                    color: darkMode ? '#E6F1FF' : '#1E293B',
                                    fontWeight: 600,
                                    fontSize: '0.9rem'
                                }}>
                                    Enter 6-digit code from your app:
                                </label>
                                <input
                                    type="text"
                                    value={code}
                                    onChange={(e) => setCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                                    placeholder="000000"
                                    maxLength={6}
                                    style={{
                                        width: '100%',
                                        padding: '1rem',
                                        fontSize: '1.5rem',
                                        textAlign: 'center',
                                        letterSpacing: '0.2rem',
                                        fontFamily: 'monospace',
                                        fontWeight: 600,
                                        borderRadius: '12px',
                                        border: darkMode ? '2px solid rgba(0, 243, 255, 0.3)' : '2px solid #E2E8F0',
                                        background: darkMode ? 'rgba(0,0,0,0.2)' : 'white',
                                        color: darkMode ? '#00F3FF' : '#1E293B',
                                        outline: 'none'
                                    }}
                                    autoFocus
                                />
                            </div>

                            {/* Buttons */}
                            <div style={{ display: 'flex', gap: '1rem', width: '100%', marginTop: '1rem' }}>
                                <button
                                    onClick={onCancel}
                                    style={{
                                        flex: 1,
                                        padding: '1rem',
                                        background: darkMode ? 'rgba(255,255,255,0.05)' : '#F3F4F6',
                                        color: darkMode ? '#E6F1FF' : '#374151',
                                        border: 'none',
                                        borderRadius: '12px',
                                        fontWeight: 700,
                                        cursor: 'pointer',
                                        fontSize: '0.95rem'
                                    }}
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleVerify}
                                    disabled={code.length !== 6 || loading}
                                    style={{
                                        flex: 1,
                                        padding: '1rem',
                                        background: code.length === 6 && !loading ? '#06B6D4' : '#94A3B8',
                                        color: 'white',
                                        border: 'none',
                                        borderRadius: '12px',
                                        fontWeight: 700,
                                        cursor: code.length === 6 && !loading ? 'pointer' : 'not-allowed',
                                        fontSize: '0.95rem'
                                    }}
                                >
                                    {loading ? 'Verifying...' : 'Verify & Enable'}
                                </button>
                            </div>
                        </div>
                    </>
                )}

                {step === 'backup' && (
                    <>
                        <h2 style={{
                            margin: '0 0 1rem',
                            fontSize: '1.8rem',
                            fontWeight: 700,
                            color: darkMode ? '#00F3FF' : '#1E293B',
                            textAlign: 'center'
                        }}>
                            ✅ 2FA Enabled Successfully!
                        </h2>
                        <p style={{
                            margin: '0 0 2rem',
                            color: darkMode ? '#94A3B8' : '#64748B',
                            textAlign: 'center',
                            fontSize: '0.95rem'
                        }}>
                            Save these backup codes in a secure location. You can use them if you lose access to your authenticator app.
                        </p>

                        <div style={{
                            padding: '2rem',
                            background: darkMode ? 'rgba(255,255,255,0.05)' : '#F8FAFC',
                            borderRadius: '12px',
                            border: darkMode ? '1px solid rgba(0, 243, 255, 0.1)' : '1px solid #E2E8F0',
                            marginBottom: '2rem'
                        }}>
                            <div style={{
                                display: 'grid',
                                gridTemplateColumns: '1fr 1fr',
                                gap: '1rem'
                            }}>
                                {backupCodes.map((code, i) => (
                                    <div key={i} style={{
                                        padding: '0.75rem',
                                        background: darkMode ? 'rgba(0,0,0,0.2)' : 'white',
                                        borderRadius: '8px',
                                        textAlign: 'center',
                                        fontFamily: 'monospace',
                                        fontWeight: 700,
                                        fontSize: '0.9rem',
                                        color: darkMode ? '#00F3FF' : '#1E293B',
                                        border: darkMode ? '1px solid rgba(0, 243, 255, 0.2)' : '1px solid #E2E8F0'
                                    }}>
                                        {code}
                                    </div>
                                ))}
                            </div>
                        </div>

                        <div style={{ display: 'flex', gap: '1rem' }}>
                            <button
                                onClick={downloadBackupCodes}
                                style={{
                                    flex: 1,
                                    padding: '1rem',
                                    background: darkMode ? 'rgba(0, 243, 255, 0.1)' : '#EFF6FF',
                                    color: darkMode ? '#00F3FF' : '#1E40AF',
                                    border: darkMode ? '1px solid rgba(0, 243, 255, 0.3)' : '1px solid #BFDBFE',
                                    borderRadius: '12px',
                                    fontWeight: 700,
                                    cursor: 'pointer',
                                    fontSize: '0.95rem'
                                }}
                            >
                                📥 Download Codes
                            </button>
                            <button
                                onClick={handleComplete}
                                style={{
                                    flex: 1,
                                    padding: '1rem',
                                    background: '#10B981',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '12px',
                                    fontWeight: 700,
                                    cursor: 'pointer',
                                    fontSize: '0.95rem'
                                }}
                            >
                                Complete Setup
                            </button>
                        </div>
                    </>
                )}
            </motion.div>
        </div>
    );
};

export default TwoFactorAuth;
