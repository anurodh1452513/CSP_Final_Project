"""
Reverse Video/Image Search Module
SRS 2.1.3: Origin Tracking via Reverse Search

Implements reverse search capabilities using:
- Google Vision API (reverse image search)
- TinEye API (reverse image search)
- Bing Visual Search
- Frame extraction for videos
- Video fingerprinting
"""

import os
import tempfile
import requests
import base64
import logging
from decouple import config

logger = logging.getLogger(__name__)


class ReverseImageSearchService:
    """
    Reverse image search to find earliest public occurrence
    and similar content across the web
    """
    
    @staticmethod
    def search_google_vision(image_path):
        """
        Use Google Cloud Vision API for reverse image search
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict: Search results with matching URLs
        """
        api_key = config('GOOGLE_VISION_API_KEY', default='')
        
        if not api_key:
            return {
                'status': 'not_configured',
                'tool': 'GoogleVision',
                'message': 'Google Vision API key not configured'
            }
        
        try:
            # Read and encode image
            with open(image_path, 'rb') as image_file:
                content = image_file.read()
            
            encoded_image = base64.b64encode(content).decode('utf-8')
            
            # Build request
            url = f'https://vision.googleapis.com/v1/images:annotate?key={api_key}'
            
            payload = {
                'requests': [{
                    'image': {'content': encoded_image},
                    'features': [{
                        'type': 'WEB_DETECTION',
                        'maxResults': 10
                    }]
                }]
            }
            
            response = requests.post(url, json=payload, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                web_detection = data.get('responses', [{}])[0].get('webDetection', {})
                
                # Extract matching pages
                pages_with_matching = web_detection.get('pagesWithMatchingImages', [])
                full_matches = web_detection.get('fullMatchingImages', [])
                partial_matches = web_detection.get('partialMatchingImages', [])
                
                results = {
                    'status': 'success',
                    'tool': 'GoogleVision',
                    'data': {
                        'matching_pages': [
                            {
                                'url': page.get('url'),
                                'title': page.get('pageTitle', 'Unknown'),
                                'score': page.get('score', 0)
                            }
                            for page in pages_with_matching[:10]
                        ],
                        'full_matches_count': len(full_matches),
                        'partial_matches_count': len(partial_matches),
                        'earliest_match': pages_with_matching[0] if pages_with_matching else None,
                        'best_guess_labels': web_detection.get('bestGuessLabels', [])
                    }
                }
                
                return results
            else:
                return {
                    'status': 'error',
                    'tool': 'GoogleVision',
                    'message': f'API error: {response.status_code}'
                }
                
        except FileNotFoundError:
            return {'status': 'error', 'tool': 'GoogleVision', 'message': 'Image file not found'}
        except Exception as e:
            logger.error(f"Google Vision API error: {e}")
            return {'status': 'error', 'tool': 'GoogleVision', 'message': str(e)}
    
    @staticmethod
    def search_tineye(image_path):
        """
        Use TinEye API for reverse image search
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict: Search results with matching URLs
        """
        api_key = config('TINEYE_API_KEY', default='')
        api_private_key = config('TINEYE_PRIVATE_KEY', default='')
        
        if not api_key or not api_private_key:
            return {
                'status': 'not_configured',
                'tool': 'TinEye',
                'message': 'TinEye API keys not configured'
            }
        
        try:
            # TinEye uses multipart form upload
            url = 'https://api.tineye.com/rest/search/'
            
            with open(image_path, 'rb') as image_file:
                files = {'image_upload': image_file}
                params = {
                    'api_key': api_key,
                }
                
                response = requests.post(url, files=files, params=params, timeout=20)
            
            if response.status_code == 200:
                data = response.json()
                matches = data.get('results', {}).get('matches', [])
                
                results = {
                    'status': 'success',
                    'tool': 'TinEye',
                    'data': {
                        'total_matches': len(matches),
                        'matches': [
                            {
                                'url': match.get('backlinks', [{}])[0].get('url'),
                                'domain': match.get('domain'),
                                'crawl_date': match.get('crawl_date'),
                                'size': f"{match.get('width')}x{match.get('height')}"
                            }
                            for match in matches[:10]
                        ],
                        'earliest_match': min(matches, key=lambda x: x.get('crawl_date', '9999')) if matches else None
                    }
                }
                
                return results
            else:
                return {
                    'status': 'error',
                    'tool': 'TinEye',
                    'message': f'API error: {response.status_code}'
                }
                
        except FileNotFoundError:
            return {'status': 'error', 'tool': 'TinEye', 'message': 'Image file not found'}
        except Exception as e:
            logger.error(f"TinEye API error: {e}")
            return {'status': 'error', 'tool': 'TinEye', 'message': str(e)}
    
    @staticmethod
    def search_bing_visual(image_path):
        """
        Use Bing Visual Search API
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict: Search results
        """
        api_key = config('BING_SEARCH_API_KEY', default='')
        
        if not api_key:
            return {
                'status': 'not_configured',
                'tool': 'BingVisual',
                'message': 'Bing Search API key not configured'
            }
        
        try:
            url = 'https://api.bing.microsoft.com/v7.0/images/visualsearch'
            # Ensure header values are strings to satisfy typed HTTP client signatures
            headers = {'Ocp-Apim-Subscription-Key': str(api_key)}
            
            with open(image_path, 'rb') as image_file:
                files = {'image': image_file}
                response = requests.post(url, headers=headers, files=files, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                tags = data.get('tags', [])
                
                similar_images = []
                for tag in tags:
                    actions = tag.get('actions', [])
                    for action in actions:
                        if action.get('actionType') == 'VisualSearch':
                            similar_images.extend(action.get('data', {}).get('value', []))
                
                return {
                    'status': 'success',
                    'tool': 'BingVisual',
                    'data': {
                        'similar_images': [
                            {
                                'url': img.get('contentUrl'),
                                'thumbnail': img.get('thumbnailUrl'),
                                'host': img.get('hostPageDomainFriendlyName')
                            }
                            for img in similar_images[:10]
                        ],
                        'total_results': len(similar_images)
                    }
                }
            else:
                return {
                    'status': 'error',
                    'tool': 'BingVisual',
                    'message': f'API error: {response.status_code}'
                }
                
        except FileNotFoundError:
            return {'status': 'error', 'tool': 'BingVisual', 'message': 'Image file not found'}
        except Exception as e:
            logger.error(f"Bing Visual Search error: {e}")
            return {'status': 'error', 'tool': 'BingVisual', 'message': str(e)}
    
    @staticmethod
    def comprehensive_search(image_path):
        """
        Run all available reverse search engines and compile results
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict: Comprehensive results from all engines
        """
        results = {
            'google_vision': ReverseImageSearchService.search_google_vision(image_path),
            'tineye': ReverseImageSearchService.search_tineye(image_path),
            'bing_visual': ReverseImageSearchService.search_bing_visual(image_path)
        }
        
        # Aggregate earliest matches
        all_matches = []
        
        for engine, result in results.items():
            if result.get('status') == 'success':
                data = result.get('data', {})
                if engine == 'google_vision':
                    all_matches.extend(data.get('matching_pages', []))
                elif engine == 'tineye':
                    all_matches.extend(data.get('matches', []))
                elif engine == 'bing_visual':
                    all_matches.extend(data.get('similar_images', []))
        
        return {
            'status': 'success',
            'engines_used': [k for k, v in results.items() if v.get('status') == 'success'],
            'individual_results': results,
            'aggregated_matches': all_matches,
            'total_unique_sources': len(set(m.get('url') or m.get('domain', '') for m in all_matches)),
            'message': f'Found {len(all_matches)} matches across {len([v for v in results.values() if v.get("status") == "success"])} search engines'
        }


class ReverseVideoSearch:
    """Search for video instances across the web"""
    
    @staticmethod
    def search_video(video_path):
        """
        Perform reverse search on a video by extracting and searching key frames
        
        Args:
            video_path: Path to video file
            
        Returns:
            dict: Search results
        """
        try:
            import cv2
            from scans.perceptual_hash import PerceptualHasher
            
            # Extract key frames
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            if total_frames == 0:
                return {
                    'status': 'error',
                    'message': 'Unable to read video frames'
                }
            
            # Sample 5 frames: beginning, 25%, middle, 75%, end
            frame_indices = [0, total_frames // 4, total_frames // 2, 3 * total_frames // 4, total_frames - 1]
            frames = []
            
            for idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                if ret:
                    frames.append((idx, frame))
            
            cap.release()
            
            if not frames:
                return {
                    'status': 'error',
                    'message': 'No frames extracted'
                }
            
            # Search each frame using reverse image search
            frame_results = []
            
            for frame_idx, frame in frames:
                # Save frame temporarily
                temp_path = tempfile.mktemp(suffix='.jpg')
                cv2.imwrite(temp_path, frame)
                
                # Reverse search this frame
                search_result = ReverseImageSearchService.comprehensive_search(temp_path)
                
                frame_results.append({
                    'frame_index': frame_idx,
                    'timestamp': frame_idx / cap.get(cv2.CAP_PROP_FPS) if cap.get(cv2.CAP_PROP_FPS) > 0 else 0,
                    'search_results': search_result
                })
                
                # Cleanup
                try:
                    os.remove(temp_path)
                except:
                    pass
            
            # Aggregate all matches from all frames
            all_matches = []
            for fr in frame_results:
                all_matches.extend(fr['search_results'].get('aggregated_matches', []))
            
            return {
                'status': 'success',
                'data': {
                    'total_frames': total_frames,
                    'sampled_frames': len(frames),
                    'frame_results': frame_results,
                    'total_matches': len(all_matches),
                    'unique_sources': len(set(m.get('url') or m.get('domain', '') for m in all_matches)),
                    'message': 'Video reverse search complete via frame analysis'
                },
                'message': 'Reverse video search completed'
            }
            
        except Exception as e:
            logger.error(f"Reverse video search error: {e}")
            return {
                'status': 'error',
                'message': f'Reverse video search error: {str(e)}'
            }
    
    @staticmethod
    def search_image_reverse(image_path):
        """
        Perform reverse image search using all available engines
        
        Args:
            image_path: Path to image file
            
        Returns:
            dict: Search results
        """
        return ReverseImageSearchService.comprehensive_search(image_path)


def reverse_search(file_path, file_type='image'):
    """
    Main entry point for reverse search
    
    Args:
        file_path: Path to file
        file_type: 'image' or 'video'
        
    Returns:
        dict: Search results
    """
    searcher = ReverseVideoSearch()
    
    if file_type == 'video':
        return searcher.search_video(file_path)
    else:
        return searcher.search_image_reverse(file_path)


# ==========================================
# OSINT STUB FUNCTIONS (Academic Prototype)
# ==========================================

def reverse_image_search(image_path):
    """
    OSINT: Reverse Image Search
    Target: Google Vision API
    """
    return ReverseImageSearchService.search_google_vision(image_path)



