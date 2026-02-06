"""
Platform API Integration Module
SRS 2.1.6: Platform-specific content tracking

Integrates with social media platform APIs for content tracking:
- YouTube Data API (FULL implementation)
- TikTok API (placeholder - requires partnership)
- Instagram Graph API (placeholder - requires business account)
- Twitter/X API v2 (placeholder - requires elevated access)
- Facebook Graph API (placeholder - requires app approval)

Note: Some platforms have restricted API access requiring developer partnerships.
"""

import requests
from datetime import datetime
from decouple import config
import logging

logger = logging.getLogger(__name__)


class PlatformAPIBase:
    """Base class for platform API integrations"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.session = requests.Session()
    
    def search_content(self, query):
        """Search for content on platform"""
        raise NotImplementedError
    
    def get_metadata(self, content_id):
        """Get metadata for specific content"""
        raise NotImplementedError


class YouTubeAPI(PlatformAPIBase):
    """
    YouTube Data API v3 integration (FULL implementation)
    Requires: YOUTUBE_API_KEY in environment
    """
    
    BASE_URL = "https://www.googleapis.com/youtube/v3"
    
    def search_video(self, query, max_results=10):
        """
        Search for videos on YouTube
        
        Args:
            query: Search query
            max_results: Maximum results to return (1-50)
            
        Returns:
            dict: Search results with video metadata
        """
        if not self.api_key:
            return {
                'status': 'not_configured',
                'message': 'YouTube API key not configured. Set YOUTUBE_API_KEY in .env'
            }
        
        try:
            url = f"{self.BASE_URL}/search"
            params = {
                'part': 'snippet',
                'q': query,
                'maxResults': min(max_results, 50),
                'key': self.api_key,
                'type': 'video',
                'order': 'relevance'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 403:
                return {
                    'status': 'error',
                    'message': 'YouTube API quota exceeded or invalid API key'
                }
            
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get('items', []):
                results.append({
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'],
                    'channel': item['snippet']['channelTitle'],
                    'channel_id': item['snippet']['channelId'],
                    'published_at': item['snippet']['publishedAt'],
                    'thumbnail_url': item['snippet']['thumbnails']['high']['url'],
                    'url': f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                })
            
            return {
                'status': 'success',
                'platform': 'YouTube',
                'results': results,
                'total': len(results),
                'query': query
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"YouTube API request error: {e}")
            return {
                'status': 'error',
                'message': f'YouTube API error: {str(e)}'
            }
    
    def get_video_details(self, video_id):
        """
        Get detailed information about a specific video
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            dict: Video metadata including statistics
        """
        if not self.api_key:
            return {'status': 'not_configured', 'message': 'API key required'}
        
        try:
            url = f"{self.BASE_URL}/videos"
            params = {
                'part': 'snippet,statistics,contentDetails,status',
                'id': video_id,
                'key': self.api_key
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if not data.get('items'):
                return {'status': 'error', 'message': 'Video not found'}
            
            item = data['items'][0]
            snippet = item['snippet']
            stats = item['statistics']
            details = item['contentDetails']
            
            return {
                'status': 'success',
                'platform': 'YouTube',
                'data': {
                    'video_id': video_id,
                    'title': snippet['title'],
                    'description': snippet['description'],
                    'channel': snippet['channelTitle'],
                    'channel_id': snippet['channelId'],
                    'published_at': snippet['publishedAt'],
                    'thumbnail_url': snippet['thumbnails']['high']['url'],
                    'tags': snippet.get('tags', []),
                    'category_id': snippet.get('categoryId'),
                    'views': int(stats.get('viewCount', 0)),
                    'likes': int(stats.get('likeCount', 0)),
                    'comments': int(stats.get('commentCount', 0)),
                    'duration': details['duration'],
                    'definition': details.get('definition', 'sd'),
                    'url': f"https://www.youtube.com/watch?v={video_id}"
                }
            }
            
        except Exception as e:
            logger.error(f"YouTube video details error: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def search_channel_videos(self, channel_id, max_results=25):
        """
        Get videos from a specific channel
        
        Args:
            channel_id: YouTube channel ID
            max_results: Maximum results to return
            
        Returns:
            dict: List of videos from the channel
        """
        if not self.api_key:
            return {'status': 'not_configured', 'message': 'API key required'}
        
        try:
            url = f"{self.BASE_URL}/search"
            params = {
                'part': 'snippet',
                'channelId': channel_id,
                'maxResults': max_results,
                'order': 'date',
                'type': 'video',
                'key': self.api_key
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            videos = []
            for item in data.get('items', []):
                videos.append({
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'published_at': item['snippet']['publishedAt'],
                    'thumbnail_url': item['snippet']['thumbnails']['default']['url'],
                    'url': f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                })
            
            return {
                'status': 'success',
                'platform': 'YouTube',
                'channel_id': channel_id,
                'videos': videos,
                'total': len(videos)
            }
            
        except Exception as e:
            logger.error(f"YouTube channel search error: {e}")
            return {'status': 'error', 'message': str(e)}


class TwitterAPI(PlatformAPIBase):
    """
    Twitter/X API v2 integration (placeholder)
    Requires: Twitter Developer Account with elevated access
    """
    
    BASE_URL = "https://api.twitter.com/2"
    
    def search_tweets(self, query, max_results=10):
        """
        Search for tweets (requires Twitter API v2 Bearer Token)
        
        Note: Twitter API v2 requires elevated access for most endpoints
        Basic tier has very limited functionality
        """
        if not self.api_key:
            return {
                'status': 'not_configured',
                'message': 'Twitter API credentials not configured. Requires bearer token and elevated access.'
            }
        
        # Implementation requires Twitter API v2 bearer token
        return {
            'status': 'not_implemented',
            'message': 'Twitter API integration requires developer account with elevated access and bearer token. See: https://developer.twitter.com/en/docs/twitter-api'
        }


class InstagramAPI(PlatformAPIBase):
    """Instagram Graph API integration (placeholder)"""
    
    def search_posts(self, hashtag):
        """
        Search Instagram posts by hashtag
        
        Note: Requires Instagram Graph API access
        Limited to business/creator accounts
        """
        return {
            'status': 'not_implemented',
            'message': 'Instagram API requires Graph API access token and business account'
        }


class TikTokAPI(PlatformAPIBase):
    """TikTok API integration (placeholder)"""
    
    def search_videos(self, query):
        """
        Search TikTok videos
        
        Note: TikTok API access is restricted
        """
        return {
            'status': 'not_implemented',
            'message': 'TikTok API access requires partnership agreement'
        }


class FacebookAPI(PlatformAPIBase):
    """
    Facebook Graph API integration (placeholder)
    Requires: App-level access token with specific permissions
    """
    
    def search_posts(self, query):
        """
        Search Facebook posts (requires approved Facebook App)
        
        Note: Facebook Graph API requires app approval and user access tokens
        """
        return {
            'status': 'not_implemented',
            'message': 'Facebook API requires approved app and user access tokens. See: https://developers.facebook.com/docs/graph-api'
        }


class PlatformSearchService:
    """
    Unified service for searching across platforms
    Auto-loads API keys from environment
    """
    
    def __init__(self, youtube_key=None, twitter_key=None):
        # Auto-load from environment if not provided
        youtube_key = youtube_key or config('YOUTUBE_API_KEY', default='')
        twitter_key = twitter_key or config('TWITTER_BEARER_TOKEN', default='')
        
        self.youtube = YouTubeAPI(youtube_key)
        self.twitter = TwitterAPI(twitter_key)
        self.instagram = InstagramAPI()
        self.tiktok = TikTokAPI()
        self.facebook = FacebookAPI()
    
    def search_all_platforms(self, query, max_results=10):
        """
        Search for content across all available platforms
        
        Args:
            query: Search query
            max_results: Maximum results per platform
            
        Returns:
            dict: Combined results from all platforms with status
        """
        results = {
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'platforms': {},
            'summary': {
                'total_results': 0,
                'platforms_searched': 0,
                'platforms_available': 0
            }
        }
        
        # YouTube
        yt_results = self.youtube.search_video(query, max_results)
        results['platforms']['YouTube'] = yt_results
        if yt_results['status'] == 'success':
            results['summary']['total_results'] += yt_results['total']
            results['summary']['platforms_available'] += 1
        results['summary']['platforms_searched'] += 1
        
        # Twitter (placeholder)
        tw_results = self.twitter.search_tweets(query, max_results)
        results['platforms']['Twitter'] = tw_results
        if tw_results['status'] == 'success':
            results['summary']['platforms_available'] += 1
        results['summary']['platforms_searched'] += 1
        
        # Instagram (placeholder)
        ig_results = self.instagram.search_posts(query)
        results['platforms']['Instagram'] = ig_results
        results['summary']['platforms_searched'] += 1
        
        # TikTok (placeholder)
        tt_results = self.tiktok.search_videos(query)
        results['platforms']['TikTok'] = tt_results
        results['summary']['platforms_searched'] += 1
        
        # Facebook (placeholder)
        fb_results = self.facebook.search_posts(query)
        results['platforms']['Facebook'] = fb_results
        results['summary']['platforms_searched'] += 1
        
        return results
    
    def get_api_status(self):
        """
        Check which platform APIs are configured and available
        
        Returns:
            dict: Status of each platform API
        """
        return {
            'YouTube': 'configured' if self.youtube.api_key else 'not_configured',
            'Twitter': 'configured' if self.twitter.api_key else 'not_configured',
            'Instagram': 'not_implemented',
            'TikTok': 'not_implemented',
            'Facebook': 'not_implemented'
        }


def search_content_across_platforms(query, youtube_api_key=None, max_results=10):
    """
    Main entry point for cross-platform content search
    
    Args:
        query: Search query (video title, hashtag, etc.)
        youtube_api_key: Optional YouTube API key (loads from env if not provided)
        max_results: Maximum results per platform
        
    Returns:
        dict: Search results with platform availability status
    """
    service = PlatformSearchService(youtube_key=youtube_api_key)
    return service.search_all_platforms(query, max_results)


def get_youtube_video_info(video_id, api_key=None):
    """
    Get detailed information about a specific YouTube video
    
    Args:
        video_id: YouTube video ID
        api_key: Optional API key (loads from env if not provided)
        
    Returns:
        dict: Video details including statistics
    """
    api_key = api_key or config('YOUTUBE_API_KEY', default='')
    youtube = YouTubeAPI(api_key)
    return youtube.get_video_details(video_id)



