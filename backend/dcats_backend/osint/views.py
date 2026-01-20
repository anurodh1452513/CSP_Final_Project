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
                # Simple, reliable WHOIS implementation
                result = {
                    'domain': query,
                    'status': 'Analysis in progress'
                }
                
                # Step 1: Resolve IP via socket
                import socket
                try:
                    ip = socket.gethostbyname(query)
                    result['resolved_ip'] = ip
                    result['dns_status'] = 'Active/Resolvable'
                except Exception as e:
                    result['dns_status'] = f'Unresolvable: {str(e)}'
                
                # Step 2: Try local whois command
                whois_found = False
                try:
                    proc = subprocess.run(['whois', query], capture_output=True, text=True, timeout=5)
                    if proc.returncode == 0 and proc.stdout.strip():
                        whois_found = True
                        # Parse key fields
                        lines = proc.stdout.split('\n')
                        for line in lines:
                            line_lower = line.lower()
                            if 'registrar:' in line_lower:
                                result['registrar'] = line.split(':', 1)[1].strip()
                            elif 'creation date:' in line_lower or 'created:' in line_lower:
                                result['creation_date'] = line.split(':', 1)[1].strip()
                            elif 'expir' in line_lower:
                                result['expiry_date'] = line.split(':', 1)[1].strip()
                        
                        # If we got some data, add raw output
                        result['raw_output'] = proc.stdout[:1000]
                        result['lookup_method'] = 'System WHOIS'
                except (FileNotFoundError, Exception):
                    pass
                
                # Step 3: Global Heuristic Fallback (if no command line whois)
                if not whois_found:
                    result['lookup_method'] = 'Network Heuristics'
                    # We already have IP, let's try to get more via socket reverse lookup if possible
                    try:
                        host_info = socket.gethostbyaddr(result.get('resolved_ip', ''))
                        result['hostname'] = host_info[0]
                    except:
                        pass
                    
                    # Provide informative suggestions for manual lookup
                    result['note'] = 'System WHOIS tool not detected on this host environment.'
                    result['external_resources'] = {
                        'WHO.IS': f'https://who.is/whois/{query}',
                        'Whois.com': f'https://www.whois.com/whois/{query}',
                        'ICANN Lookup': f'https://lookup.icann.org/en/lookup?q={query}'
                    }
                    
                    if 'resolved_ip' in result:
                        result['status'] = 'Basic network identity verified'
                    else:
                        result['status'] = 'Domain lookup failed'
                        result['error'] = 'Could not resolve domain or perform WHOIS'
                    
            elif tool == 'dns':
                # Use socket for DNS lookup
                import socket
                try:
                    # A records
                    try:
                        a_records = socket.gethostbyname_ex(query)[2]
                    except:
                        a_records = []
                        
                    result = {
                        'A': a_records,
                        'message': 'Basic DNS lookup successful'
                    }
                except Exception as e:
                    result = {'error': str(e)}
                    
            elif tool == 'ip':
                # Use ip-api.com for free IP geolocation
                try:
                    resp = requests.get(f'http://ip-api.com/json/{query}', timeout=5)
                    if resp.status_code == 200:
                        data = resp.json()
                        result = {
                            'isp': data.get('isp'),
                            'org': data.get('org'),
                            'country': data.get('country'),
                            'city': data.get('city'),
                            'asn': data.get('as')
                        }
                    else:
                        result = {'error': 'IP lookup failed'}
                except Exception as e:
                    result = {'error': str(e)}
            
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
                # Wayback Machine logic
                try:
                    resp = requests.get(f'https://archive.org/wayback/available?url={query}', timeout=8)
                    if resp.status_code == 200:
                        data = resp.json()
                        snapshots = data.get('archived_snapshots', {})
                        if snapshots:
                            result = {
                                'available': True,
                                'closest': snapshots.get('closest', {}).get('url'),
                                'timestamp': snapshots.get('closest', {}).get('timestamp'),
                                'message': 'Historical snapshot found in Wayback Machine'
                            }
                        else:
                            result = {'available': False, 'message': 'No archived versions found'}
                    else:
                        result = {'error': 'Archive.org lookup failed'}
                except Exception as e:
                    result = {'error': str(e)}
            
            else:
                return Response({'error': 'Invalid tool selected'}, status=400)
                
            return Response(result)
            
        except Exception as e:
            return Response({'error': str(e)}, status=500)
