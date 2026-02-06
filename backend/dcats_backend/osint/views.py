"""
OSINT Tool Status API View
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
import subprocess
import requests
import os
from .services import ExifToolService, FFprobeService
from scans.models import SystemSettings
from django.conf import settings


class OSINTStatusView(APIView):
    """
    Get real-time status of all OSINT tools
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        tools_status = []
        
        # 1. ExifTool (Local)
        try:
            exif_path = ExifToolService._get_exiftool_path()
            if exif_path == 'exiftool':
                result = subprocess.run(['exiftool', '-ver'], capture_output=True, timeout=2)
                exiftool_status = 'ready' if result.returncode == 0 else 'error'
            else:
                exiftool_status = 'ready' if os.path.exists(exif_path) else 'error'
        except Exception:
            exiftool_status = 'error'
        
        tools_status.append({
            'name': 'ExifTool',
            'status': exiftool_status,
            'type': 'local',
            'description': 'Metadata Extraction'
        })
        
        # 2. FFprobe (Local)
        try:
            ff_path = FFprobeService._get_ffprobe_path()
            if ff_path == 'ffprobe':
                result = subprocess.run(['ffprobe', '-version'], capture_output=True, timeout=2)
                ffprobe_status = 'ready' if result.returncode == 0 else 'error'
            else:
                ffprobe_status = 'ready' if os.path.exists(ff_path) else 'error'
        except Exception:
            ffprobe_status = 'error'
        
        tools_status.append({
            'name': 'FFprobe',
            'status': ffprobe_status,
            'type': 'local',
            'description': 'Media Stream Analysis'
        })
        
        # 3. Shodan (API)
        db_settings = SystemSettings.load()
        shodan_key = db_settings.shodan_api_key or getattr(settings, 'SHODAN_API_KEY', None)
        tools_status.append({
            'name': 'Shodan',
            'status': 'ready' if shodan_key else 'disconnected',
            'type': 'api',
            'description': 'IP & Domain Intelligence'
        })
        
        # 4. VirusTotal (API)
        vt_key = db_settings.virustotal_api_key or getattr(settings, 'VIRUSTOTAL_API_KEY', None)
        tools_status.append({
            'name': 'VirusTotal',
            'status': 'ready' if vt_key else 'disconnected',
            'type': 'api',
            'description': 'File & URL Reputation'
        })
        
        # 5. WHOIS (Local)
        try:
            result = subprocess.run(['whois', '--version'], capture_output=True, timeout=2)
            whois_status = 'available'  # WHOIS is typically available but not auto-run
        except FileNotFoundError:
            whois_status = 'error'
        except Exception:
            whois_status = 'available'
        
        tools_status.append({
            'name': 'WHOIS',
            'status': whois_status,
            'type': 'local',
            'description': 'Domain Registration Info'
        })
        
        # 6. Maltego (Placeholder)
        tools_status.append({
            'name': 'Maltego',
            'status': 'available',
            'type': 'integration',
            'description': 'Entity Relationship Mapping'
        })
        
        return Response({
            'tools': tools_status,
            'summary': {
                'total': len(tools_status),
                'ready': len([t for t in tools_status if t['status'] == 'ready']),
                'disconnected': len([t for t in tools_status if t['status'] == 'disconnected']),
                'available': len([t for t in tools_status if t['status'] == 'available']),
                'error': len([t for t in tools_status if t['status'] == 'error'])
            }
        })
class OSINTLookupView(APIView):
    """
    Perform rapid OSINT lookup (WHOIS, DNS, IP)
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        tool = request.data.get('tool')
        query = request.data.get('query')
        
        if not query:
            return Response({'error': 'Query is required'}, status=400)
            
        result = {}
        
        try:

            if tool == 'whois':
                from .services import WHOISService
                # Use robust service with RDAP fallback
                res = WHOISService.analyze(query)
                if res['status'] == 'success':
                    result = res['data']
                    result['lookup_method'] = res.get('tool', 'WHOIS/RDAP')
                else:
                    # Provide helpful context if it fails
                    result = {
                        'error': res['message'], 
                        'status': res['status'],
                        'lookup_method': 'WHOIS Service'
                    }
                    
            elif tool == 'dns':
                from .services import DNSService
                res = DNSService.analyze(query)
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message'], 'status': res['status']}
                    
            elif tool == 'ip':
                from .services import IPGeolocationService
                res = IPGeolocationService.analyze(query)
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message'], 'status': res['status']}
            
            elif tool == 'ssl':
                from .services import SSLService
                res = SSLService.analyze(query)
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message']}
            
            elif tool == 'writing_style':
                from .services import WritingStyleService
                res = WritingStyleService.analyze(query) # query is text here
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message'], 'status': res.get('status')}
            
            elif tool == 'historical':
                from .services import WaybackMachineService
                res = WaybackMachineService.analyze(query)
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message'], 'status': res['status']}
            
            elif tool == 'shodan':
                from .services import ShodanService
                # Shodan expects IP or Domain
                res = ShodanService.analyze(query)
                if res['status'] == 'success':
                    result = res['data']
                    result['source'] = 'Shodan API'
                else:
                    result = {'error': res['message'], 'status': res['status']}
            
            elif tool == 'virustotal':
                from .services import VirusTotalService
                # Check if query is file path or URL
                if os.path.exists(query):
                    res = VirusTotalService.analyze_file(query)
                else:
                    res = VirusTotalService.analyze_url(query)
                
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message'], 'status': res['status']}
            
            elif tool == 'maltego':
                from .services import MaltegoService
                # Maltego integration via internal transform engine
                # Requires identity data structure, but here we perform a basic entity resolution
                identity_stub = {'name': query, 'address': None}
                res = MaltegoService.resolve_entities(identity_stub)
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message'], 'status': res['status']}

            elif tool == 'social_footprint':
                from .services import SocialFootprintService
                # Checks if query is URL or just a name (heuristic)
                is_url = 'http' in query or 'www.' in query
                res = SocialFootprintService.trace(url=query if is_url else None, filename=None if is_url else query)
                
                if res['status'] == 'success':
                    result = res['data']
                else:
                    result = {'error': res['message'], 'status': res['status']}

            elif tool == 'perceptual_hash':
                from .services import PerceptualHashService
                if os.path.exists(query):
                    res = PerceptualHashService.analyze(query)
                    if res['status'] == 'success':
                        result = res['data']
                    else:
                        result = {'error': res['message'], 'status': res['status']}
                else:
                    result = {'error': 'File path not found for perceptual hash analysis', 'status': 'error'}
            
            else:
                return Response({'error': 'Invalid tool selected'}, status=400)

                
            return Response(result)
            
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class ReverseSearchView(APIView):
    """
    Reverse image/video search API endpoint
    SRS 2.1.3: Origin Tracking via Reverse Search
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Perform reverse search on uploaded file
        
        Body params:
        - file: Image or video file
        - type: 'image' or 'video'
        """
        try:
            from .reverse_search import ReverseImageSearchService, ReverseVideoSearch
            import os
            
            if 'file' not in request.FILES:
                return Response({'error': 'No file provided'}, status=400)
            
            uploaded_file = request.FILES['file']
            file_type = request.data.get('type', 'image')
            
            # Save temporarily
            import tempfile
            temp_dir = tempfile.mkdtemp()
            temp_path = os.path.join(temp_dir, uploaded_file.name)
            
            with open(temp_path, 'wb+') as f:
                for chunk in uploaded_file.chunks():
                    f.write(chunk)
            
            # Perform reverse search
            if file_type == 'video':
                searcher = ReverseVideoSearch()
                result = searcher.search_video(temp_path)
            else:
                result = ReverseImageSearchService.comprehensive_search(temp_path)
            
            # Cleanup
            try:
                os.remove(temp_path)
                os.rmdir(temp_dir)
            except:
                pass
            
            return Response(result)
            
        except Exception as e:
            return Response({'error': str(e), 'status': 'error'}, status=500)
    
    def get(self, request):
        """
        Check reverse search API status
        """
        from .reverse_search import ReverseImageSearchService
        from decouple import config
        
        status = {
            'google_vision': 'configured' if config('GOOGLE_VISION_API_KEY', default='') else 'not_configured',
            'tineye': 'configured' if config('TINEYE_API_KEY', default='') and config('TINEYE_PRIVATE_KEY', default='') else 'not_configured',
            'bing_visual': 'configured' if config('BING_SEARCH_API_KEY', default='') else 'not_configured',
        }
        
        return Response({
            'status': 'operational',
            'engines': status,
            'available_engines': len([v for v in status.values() if v == 'configured']),
            'message': 'Reverse search service ready'
        })




