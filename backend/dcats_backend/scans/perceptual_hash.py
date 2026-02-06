"""
Perceptual Hashing Module for Content Similarity Detection

Implements multiple perceptual hashing algorithms:
- pHash (Perceptual Hash): Robust to minor modifications
- dHash (Difference Hash): Fast, good for finding duplicates
- aHash (Average Hash): Simple and fast

These hashes allow detection of:
- Exact duplicates
- Slightly modified versions (cropped, resized, compressed)
- Similar content across platforms
"""

import imagehash
from PIL import Image
import io
import os
import logging

logger = logging.getLogger(__name__)


class PerceptualHasher:
    """Generate and compare perceptual hashes for images and videos"""
    
    def __init__(self, hash_size=8):
        """
        Initialize the hasher
        
        Args:
            hash_size: Size of the hash (default 8 = 64-bit hash)
        """
        self.hash_size = hash_size
    
    def compute_hashes(self, file_path):
        """
        Compute all three perceptual hashes for an image
        
        Args:
            file_path: Path to the image file
            
        Returns:
            dict: Dictionary containing phash, dhash, and ahash as strings
        """
        try:
            image = Image.open(file_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Compute all three hashes
            phash = str(imagehash.phash(image, hash_size=self.hash_size))
            dhash = str(imagehash.dhash(image, hash_size=self.hash_size))
            ahash = str(imagehash.average_hash(image, hash_size=self.hash_size))
            
            return {
                'phash': phash,
                'dhash': dhash,
                'ahash': ahash
            }
        except Exception as e:
            logger.error(f"Error computing hashes for {file_path}: {e}")
            return {
                'phash': None,
                'dhash': None,
                'ahash': None
            }
    
    def compute_hashes_from_bytes(self, image_bytes):
        """
        Compute hashes from image bytes (for uploaded files)
        
        Args:
            image_bytes: Image data as bytes
            
        Returns:
            dict: Dictionary containing phash, dhash, and ahash as strings
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))
            
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            phash = str(imagehash.phash(image, hash_size=self.hash_size))
            dhash = str(imagehash.dhash(image, hash_size=self.hash_size))
            ahash = str(imagehash.average_hash(image, hash_size=self.hash_size))
            
            return {
                'phash': phash,
                'dhash': dhash,
                'ahash': ahash
            }
        except Exception as e:
            logger.error(f"Error computing hashes from bytes: {e}")
            return {
                'phash': None,
                'dhash': None,
                'ahash': None
            }
    
    @staticmethod
    def hamming_distance(hash1, hash2):
        """
        Calculate Hamming distance between two hashes
        
        Args:
            hash1: First hash string
            hash2: Second hash string
            
        Returns:
            int: Hamming distance (number of differing bits)
        """
        if not hash1 or not hash2:
            return None
        
        try:
            h1 = imagehash.hex_to_hash(hash1)
            h2 = imagehash.hex_to_hash(hash2)
            return h1 - h2
        except Exception as e:
            logger.error(f"Error calculating Hamming distance: {e}")
            return None
    
    @staticmethod
    def similarity_score(hash1, hash2, max_distance=64):
        """
        Calculate similarity score (0-100%) between two hashes
        
        Args:
            hash1: First hash string
            hash2: Second hash string
            max_distance: Maximum possible Hamming distance (default 64 for 8x8 hash)
            
        Returns:
            float: Similarity percentage (0-100)
        """
        distance = PerceptualHasher.hamming_distance(hash1, hash2)
        
        if distance is None:
            return 0.0
        
        # Convert distance to similarity percentage
        similarity = ((max_distance - distance) / max_distance) * 100
        return round(similarity, 2)
    
    @staticmethod
    def are_similar(hash1, hash2, threshold=90):
        """
        Check if two hashes represent similar images
        
        Args:
            hash1: First hash string
            hash2: Second hash string
            threshold: Similarity threshold percentage (default 90%)
            
        Returns:
            bool: True if images are similar
        """
        similarity = PerceptualHasher.similarity_score(hash1, hash2)
        return similarity >= threshold if similarity is not None else False


def extract_video_frame(video_path, frame_number=0):
    """
    Extract a frame from a video for hashing
    
    Args:
        video_path: Path to video file
        frame_number: Frame to extract (default 0 = first frame)
        
    Returns:
        PIL.Image: Extracted frame
    """
    try:
        import cv2
        
        cap = cv2.VideoCapture(video_path)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            return Image.fromarray(frame_rgb)
        return None
    except Exception as e:
        logger.error(f"Error extracting video frame: {e}")
        return None


def compute_video_hash(video_path, num_frames=5):
    """
    Compute perceptual hash for a video by sampling multiple frames
    
    Args:
        video_path: Path to video file
        num_frames: Number of frames to sample
        
    Returns:
        dict: Average hashes across sampled frames
    """
    try:
        import cv2
        
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        
        if total_frames == 0:
            return None
        
        # Sample frames evenly throughout the video
        frame_indices = [int(i * total_frames / num_frames) for i in range(num_frames)]
        
        hasher = PerceptualHasher()
        phashes = []
        dhashes = []
        ahashes = []
        
        for frame_idx in frame_indices:
            frame = extract_video_frame(video_path, frame_idx)
            if frame:
                # Convert frame to bytes
                img_byte_arr = io.BytesIO()
                frame.save(img_byte_arr, format='PNG')
                img_byte_arr = img_byte_arr.getvalue()
                
                hashes = hasher.compute_hashes_from_bytes(img_byte_arr)
                if hashes['phash']:
                    phashes.append(hashes['phash'])
                    dhashes.append(hashes['dhash'])
                    ahashes.append(hashes['ahash'])
        
        # Return the hash of the middle frame as representative
        if phashes:
            mid_idx = len(phashes) // 2
            return {
                'phash': phashes[mid_idx],
                'dhash': dhashes[mid_idx],
                'ahash': ahashes[mid_idx],
                'frame_count': len(phashes)
            }
        
        return None
    except Exception as e:
        logger.error(f"Error computing video hash: {e}")
        return None



