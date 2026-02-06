import numpy as np
from PIL import Image, ImageChops
import difflib
from scipy.io import wavfile
from scipy.fftpack import fft

class ContentComparisonEngine:
    """SRS 2.1.3: Detect differences between versions (audio, pixels, text)"""
    
    @staticmethod
    def compare_images(img_path1, img_path2):
        """Calculates visual difference between two images"""
        try:
            img1 = Image.open(img_path1).convert('RGB')
            img2 = Image.open(img_path2).convert('RGB')
            
            # Resize img2 to match img1 if needed
            if img1.size != img2.size:
                img2 = img2.resize(img1.size)
                
            diff = ImageChops.difference(img1, img2)
            stat = np.array(diff)
            diff_percentage = (np.count_nonzero(stat) / stat.size) * 100
            
            return {
                'status': 'success',
                'visual_diff': round(diff_percentage, 2),
                'similarity_score': round(100 - diff_percentage, 2),
                'note': 'Calculated via RGB pixel-wise delta analysis.'
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    @staticmethod
    def compare_text(text1, text2):
        """Calculates linguistic delta between two text snippets"""
        if not text1 or not text2:
            return {'status': 'error', 'message': 'Insufficient text data'}
            
        ratio = difflib.SequenceMatcher(None, text1, text2).ratio()
        return {
            'status': 'success',
            'similarity_ratio': round(ratio, 2),
            'diff_markers': [li for li in difflib.ndiff(text1.split(), text2.split()) if li[0] != ' ']
        }

    @staticmethod
    def compare_audio(path1, path2):
        """SRS 2.1.3: Spectral analysis to identify alterations in audio waveforms"""
        try:
            # Load audio files
            fs1, data1 = wavfile.read(path1)
            fs2, data2 = wavfile.read(path2)

            # Standardize length and sampling
            if fs1 != fs2:
                return {'status': 'error', 'message': 'Sampling rates do not match. Resampling required for comparison.'}
            
            # Simple peak frequency comparison
            length = min(len(data1), len(data2))
            d1 = data1[:length]
            d2 = data2[:length]

            # Perform FFT
            fft1 = np.abs(fft(d1))
            fft2 = np.abs(fft(d2))

            # Calculate spectral correlation
            corr = np.corrcoef(fft1[:length//2], fft2[:length//2])[0, 1]
            
            # PPO-2.0 Binary System: MATCH = AUTHENTIC, anything else = AI_GENERATED
            return {
                'status': 'success',
                'spectral_similarity': round(corr * 100, 2),
                'status_verdict': 'MATCH' if corr > 0.95 else 'ALTERED',  # Binary: MATCH or ALTERED (no SUSPICIOUS)
                'note': 'Correlation calculated via spectral FFT peak analysis.'
            }
        except Exception as e:
            return {'status': 'error', 'message': f"Audio analysis failed (WAV only): {str(e)}"}



