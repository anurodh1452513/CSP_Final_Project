import { useEffect, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { ThemeContext } from '../context/ThemeContext';
import { toast } from 'react-toastify';

const useKeyboardShortcuts = () => {
    const navigate = useNavigate();
    const { toggleTheme } = useContext(ThemeContext);

    useEffect(() => {
        const handleKeyDown = (event) => {
            // Only trigger if Alt key is pressed (to avoid interfering with normal typing)
            if (event.altKey) {
                const key = event.key.toLowerCase();

                switch (key) {
                    case 'd':
                        event.preventDefault();
                        navigate('/dashboard');
                        toast.info('Navigating to Dashboard', { autoClose: 1000 });
                        break;
                    case 's':
                        event.preventDefault();
                        navigate('/scan');
                        toast.info('Navigating to Scan', { autoClose: 1000 });
                        break;
                    case 'c':
                        event.preventDefault();
                        navigate('/cases');
                        toast.info('Navigating to Cases', { autoClose: 1000 });
                        break;
                    case 'h':
                        event.preventDefault();
                        navigate('/');
                        toast.info('Navigating to Home', { autoClose: 1000 });
                        break;
                    case 't':
                        event.preventDefault();
                        toggleTheme();
                        toast.info('Theme Toggled', { autoClose: 1000 });
                        break;
                    case 'r':
                        event.preventDefault();
                        navigate('/reports');
                        toast.info('Navigating to Reports', { autoClose: 1000 });
                        break;
                    default:
                        break;
                }
            }
        };

        window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [navigate, toggleTheme]);
};

export default useKeyboardShortcuts;
