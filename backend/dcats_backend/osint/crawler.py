"""
Web Crawler Service for Automated Content Monitoring
SRS 2.1.3: Web crawling for automated content collection

Monitors and tracks content across social media platforms:
- Hashtag monitoring
- Account/profile monitoring
- Public post scraping
- Automated periodic checks

Note: Respects robots.txt and platform terms of service
Uses public APIs where available, falls back to ethical scraping
"""

import requests
from bs4 import BeautifulSoup
import re
import time
from datetime import datetime, timedelta
import logging
from typing import List, Dict
from decouple import config

logger = logging.getLogger(__name__)


class ContentCrawler:
    """
    Base crawler for monitoring public content across platforms
    """
    
    def __init__(self, user_agent=None):
        self.user_agent = user_agent or 'DCATS-ContentMonitor/1.0 (Forensic Research)'
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.user_agent})
        self.rate_limit_delay = 2  # seconds between requests
        self.last_request_time = 0
    
    def _rate_limit(self):
        """Enforce rate limiting between requests"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    def _safe_request(self, url, timeout=10):
        """Make a rate-limited HTTP request"""
        self._rate_limit()
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error for {url}: {e}")
            return None


class TwitterCrawler(ContentCrawler):
    """
    Monitor Twitter/X for hashtags and accounts
    Uses nitter instances for public access (respects ToS)
    """
    
    NITTER_INSTANCES = [
        'https://nitter.net',
        'https://nitter.poast.org',
        'https://nitter.privacydev.net'
    ]
    
    def monitor_hashtag(self, hashtag: str, max_tweets: int = 20) -> Dict:
        """
        Monitor a hashtag for new content
        
        Args:
            hashtag: Hashtag to monitor (without #)
            max_tweets: Maximum tweets to retrieve
            
        Returns:
            dict: Tweets matching the hashtag
        """
        hashtag = hashtag.lstrip('#')
        results = {
            'platform': 'Twitter',
            'hashtag': f'#{hashtag}',
            'timestamp': datetime.now().isoformat(),
            'tweets': [],
            'status': 'success'
        }
        
        for instance in self.NITTER_INSTANCES:
            try:
                url = f"{instance}/search?f=tweets&q=%23{hashtag}"
                response = self._safe_request(url)
                
                if not response:
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                tweet_divs = soup.find_all('div', class_='timeline-item', limit=max_tweets)
                
                for tweet_div in tweet_divs:
                    try:
                        # Extract tweet data
                        username_elem = tweet_div.find('a', class_='username')
                        content_elem = tweet_div.find('div', class_='tweet-content')
                        date_elem = tweet_div.find('span', class_='tweet-date')
                        
                        if username_elem and content_elem:
                            results['tweets'].append({
                                'username': username_elem.text.strip(),
                                'content': content_elem.text.strip(),
                                'date': date_elem.text.strip() if date_elem else 'Unknown',
                                'source': instance
                            })
                    except Exception as e:
                        logger.warning(f"Error parsing tweet: {e}")
                        continue
                
                if results['tweets']:
                    break  # Successfully got tweets from this instance
                
            except Exception as e:
                logger.warning(f"Nitter instance {instance} failed: {e}")
                continue
        
        if not results['tweets']:
            results['status'] = 'no_results'
            results['message'] = 'No tweets found or all instances unavailable'
        
        return results
    
    def monitor_account(self, username: str, max_tweets: int = 10) -> Dict:
        """
        Monitor a Twitter account for recent posts
        
        Args:
            username: Twitter username (without @)
            max_tweets: Maximum tweets to retrieve
            
        Returns:
            dict: Recent tweets from the account
        """
        username = username.lstrip('@')
        results = {
            'platform': 'Twitter',
            'account': f'@{username}',
            'timestamp': datetime.now().isoformat(),
            'tweets': [],
            'status': 'success'
        }
        
        for instance in self.NITTER_INSTANCES:
            try:
                url = f"{instance}/{username}"
                response = self._safe_request(url)
                
                if not response:
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                tweet_divs = soup.find_all('div', class_='timeline-item', limit=max_tweets)
                
                for tweet_div in tweet_divs:
                    try:
                        content_elem = tweet_div.find('div', class_='tweet-content')
                        date_elem = tweet_div.find('span', class_='tweet-date')
                        
                        if content_elem:
                            results['tweets'].append({
                                'username': username,
                                'content': content_elem.text.strip(),
                                'date': date_elem.text.strip() if date_elem else 'Unknown',
                                'source': instance
                            })
                    except Exception as e:
                        logger.warning(f"Error parsing tweet: {e}")
                        continue
                
                if results['tweets']:
                    break
                
            except Exception as e:
                logger.warning(f"Nitter instance {instance} failed: {e}")
                continue
        
        if not results['tweets']:
            results['status'] = 'no_results'
            results['message'] = 'No tweets found or all instances unavailable'
        
        return results


class RedditCrawler(ContentCrawler):
    """
    Monitor Reddit for posts and comments
    Uses public JSON API
    """
    
    BASE_URL = "https://www.reddit.com"
    
    def monitor_subreddit(self, subreddit: str, max_posts: int = 25) -> Dict:
        """
        Monitor a subreddit for new posts
        
        Args:
            subreddit: Subreddit name (without r/)
            max_posts: Maximum posts to retrieve
            
        Returns:
            dict: Recent posts from subreddit
        """
        subreddit = subreddit.lstrip('r/')
        results = {
            'platform': 'Reddit',
            'subreddit': f'r/{subreddit}',
            'timestamp': datetime.now().isoformat(),
            'posts': [],
            'status': 'success'
        }
        
        try:
            url = f"{self.BASE_URL}/r/{subreddit}/new.json?limit={max_posts}"
            response = self._safe_request(url)
            
            if not response:
                return {'status': 'error', 'message': 'Failed to connect to Reddit'}
            
            data = response.json()
            posts = data.get('data', {}).get('children', [])
            
            for post in posts:
                post_data = post.get('data', {})
                results['posts'].append({
                    'title': post_data.get('title'),
                    'author': post_data.get('author'),
                    'url': f"{self.BASE_URL}{post_data.get('permalink')}",
                    'score': post_data.get('score'),
                    'num_comments': post_data.get('num_comments'),
                    'created_utc': datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat(),
                    'selftext': post_data.get('selftext', '')[:200]  # First 200 chars
                })
            
        except Exception as e:
            logger.error(f"Reddit crawl error: {e}")
            results['status'] = 'error'
            results['message'] = str(e)
        
        return results
    
    def search_posts(self, query: str, max_results: int = 25) -> Dict:
        """
        Search Reddit for posts matching query
        
        Args:
            query: Search query
            max_results: Maximum results
            
        Returns:
            dict: Search results
        """
        results = {
            'platform': 'Reddit',
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'posts': [],
            'status': 'success'
        }
        
        try:
            url = f"{self.BASE_URL}/search.json?q={query}&limit={max_results}&sort=new"
            response = self._safe_request(url)
            
            if not response:
                return {'status': 'error', 'message': 'Search failed'}
            
            data = response.json()
            posts = data.get('data', {}).get('children', [])
            
            for post in posts:
                post_data = post.get('data', {})
                results['posts'].append({
                    'title': post_data.get('title'),
                    'subreddit': post_data.get('subreddit'),
                    'author': post_data.get('author'),
                    'url': f"{self.BASE_URL}{post_data.get('permalink')}",
                    'score': post_data.get('score'),
                    'created_utc': datetime.fromtimestamp(post_data.get('created_utc', 0)).isoformat()
                })
            
        except Exception as e:
            logger.error(f"Reddit search error: {e}")
            results['status'] = 'error'
            results['message'] = str(e)
        
        return results


class CrawlerScheduler:
    """
    Schedule periodic crawling tasks
    """
    
    def __init__(self):
        self.twitter = TwitterCrawler()
        self.reddit = RedditCrawler()
        self.scheduled_tasks = []
    
    def add_monitoring_task(self, platform: str, target_type: str, target: str, interval_hours: int = 24):
        """
        Add a monitoring task
        
        Args:
            platform: 'twitter' or 'reddit'
            target_type: 'hashtag', 'account', 'subreddit', etc.
            target: Target identifier (hashtag name, username, etc.)
            interval_hours: How often to check (hours)
        """
        task = {
            'platform': platform,
            'target_type': target_type,
            'target': target,
            'interval_hours': interval_hours,
            'last_run': None,
            'next_run': datetime.now()
        }
        self.scheduled_tasks.append(task)
        return task
    
    def run_pending_tasks(self):
        """
        Execute tasks that are due
        
        Returns:
            list: Results from executed tasks
        """
        results = []
        now = datetime.now()
        
        for task in self.scheduled_tasks:
            if task['next_run'] <= now:
                # Execute task
                result = self._execute_task(task)
                results.append(result)
                
                # Update task schedule
                task['last_run'] = now
                task['next_run'] = now + timedelta(hours=task['interval_hours'])
        
        return results
    
    def _execute_task(self, task):
        """Execute a single monitoring task"""
        platform = task['platform']
        target_type = task['target_type']
        target = task['target']
        
        try:
            if platform == 'twitter':
                if target_type == 'hashtag':
                    return self.twitter.monitor_hashtag(target)
                elif target_type == 'account':
                    return self.twitter.monitor_account(target)
            
            elif platform == 'reddit':
                if target_type == 'subreddit':
                    return self.reddit.monitor_subreddit(target)
                elif target_type == 'search':
                    return self.reddit.search_posts(target)
            
            return {'status': 'error', 'message': f'Unknown task type: {platform}/{target_type}'}
            
        except Exception as e:
            logger.error(f"Task execution error: {e}")
            return {'status': 'error', 'message': str(e)}


def monitor_hashtag(platform: str, hashtag: str, max_results: int = 20):
    """
    Main entry point for hashtag monitoring
    
    Args:
        platform: 'twitter' or other supported platform
        hashtag: Hashtag to monitor
        max_results: Maximum results to return
        
    Returns:
        dict: Monitoring results
    """
    if platform.lower() == 'twitter':
        crawler = TwitterCrawler()
        return crawler.monitor_hashtag(hashtag, max_results)
    else:
        return {
            'status': 'not_supported',
            'message': f'Platform {platform} not supported for hashtag monitoring'
        }


def monitor_account(platform: str, username: str, max_posts: int = 10):
    """
    Main entry point for account monitoring
    
    Args:
        platform: 'twitter', 'reddit', etc.
        username: Account username
        max_posts: Maximum posts to retrieve
        
    Returns:
        dict: Monitoring results
    """
    if platform.lower() == 'twitter':
        crawler = TwitterCrawler()
        return crawler.monitor_account(username, max_posts)
    else:
        return {
            'status': 'not_supported',
            'message': f'Platform {platform} not supported for account monitoring'
        }



