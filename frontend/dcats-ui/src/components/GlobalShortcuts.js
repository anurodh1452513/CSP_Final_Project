import { useEffect, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { ThemeContext } from '../context/ThemeContext';

const GlobalShortcuts = () => {
    const navigate = useNavigate();
    const { toggleTheme, darkMode } = useContext(ThemeContext);

    useEffect(() => {
        const handleKeyDown = (e) => {
            // Global Search Trigger (Ctrl + K or Cmd + K)
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                toast.info("SCAN_MODULE_SEARCH: Module coming soon!", {
                    position: "top-center",
                    toastId: 'search-placeholder',
                    icon: '🔍'
                });
            }

            // Navigation Shortcuts (Alt + Key)
            if (e.altKey) {
                const key = e.key.toLowerCase();
                switch (key) {
                    case 'h':
                        navigate('/');
                        toast.info("NAV: Returning to Home", { autoClose: 1000, icon: '🏠' });
                        break;
                    case 'd':
                        navigate('/dashboard');
                        toast.info("NAV: Accessing Dashboard", { autoClose: 1000, icon: '📊' });
                        break;
                    case 's':
                        navigate('/scan');
                        toast.info("NAV: Initializing Scan", { autoClose: 1000, icon: '🔍' });
                        break;
                    case 'r':
                        navigate('/reports');
                        toast.info("NAV: Loading Reports", { autoClose: 1000, icon: '📁' });
                        break;
                    case 'c':
                        navigate('/cases');
                        toast.info("NAV: Investigator Workflow", { autoClose: 1000, icon: '💼' });
                        break;
                    case 'a':
                        navigate('/about');
                        toast.info("NAV: System Lore", { autoClose: 1000, icon: 'ℹ️' });
                        break;
                    case 't':
                        e.preventDefault();
                        toggleTheme();
                        toast.success(`THEME: ${darkMode ? 'Light' : 'Cyber-HUD'} Mode Filtered`, { autoClose: 1500, icon: '🌓' });
                        break;
                    case 'l':
                        if (window.confirm("TERMINAL_AUTH_REQUIRED: Terminate forensic session and logout?")) {
                            localStorage.removeItem('token');
                            localStorage.removeItem('user');
                            toast.warning("AUTH: Session terminated. Purging credentials...");
                            setTimeout(() => {
                                window.location.href = '/login';
                            }, 1000);
                        }
                        break;
                    case '?':
                        toast.info(
                            "KEYBOARD_COMMANDS:\nAlt+H: Home\nAlt+D: Dashboard\nAlt+S: Scan\nAlt+R: Reports\nAlt+C: Case Management\nAlt+T: Toggle Theme\nAlt+L: Emergency Logout",
                            { autoClose: 10000, icon: '⌨️' }
                        );
                        break;
                    default: break;
                }
            }
        };

        window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [navigate, toggleTheme, darkMode]);

    return null;
};

export default GlobalShortcuts;
