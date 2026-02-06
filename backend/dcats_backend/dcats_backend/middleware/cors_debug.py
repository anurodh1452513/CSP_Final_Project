import logging

class ForensicCORSDebugMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "OPTIONS":
            from django.http import HttpResponse
            print(f"\n--- [NUCLEAR] CORS PREFLIGHT INTERCEPT ---")
            print(f"Origin: {request.META.get('HTTP_ORIGIN')}")
            print(f"Headers: {request.META.get('HTTP_ACCESS_CONTROL_REQUEST_HEADERS')}")
            
            response = HttpResponse(status=204) # 204 No Content is standard for OPTIONS
            origin = request.META.get('HTTP_ORIGIN', '*')
            response["Access-Control-Allow-Origin"] = origin
            response["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS, PATCH, DELETE, PUT"
            response["Access-Control-Allow-Headers"] = "accept, authorization, cache-control, content-type, expires, pragma, x-csrftoken, x-requested-with, access-control-allow-private-network"
            response["Access-Control-Allow-Private-Network"] = "true"
            response["Access-Control-Max-Age"] = "86400"
            response["Access-Control-Allow-Credentials"] = "false"
            
            print(f"Response: 204 OK (Forced Headers Applied)")
            print(f"--- END NUCLEAR DEBUG ---\n")
            return response

        # Logging for actual requests (GET, POST, etc.)
        print(f"\n>>> [FOLLOW-THROUGH] Request: {request.method} {request.path}")
        print(f">>> Origin: {request.META.get('HTTP_ORIGIN')}")
        print(f">>> Auth: {request.META.get('HTTP_AUTHORIZATION', 'NONE')[:20]}...")

        response = self.get_response(request)
        
        # Ensure CORS headers are also on actual responses
        origin = request.META.get('HTTP_ORIGIN', '*')
        response["Access-Control-Allow-Origin"] = origin
        response["Access-Control-Allow-Private-Network"] = "true"
        
        print(f"<<< [FOLLOW-THROUGH] Response Status: {response.status_code}")
        print(f"<<< Origin Set: {response.get('Access-Control-Allow-Origin')}")
        print(f">>> END FOLLOW-THROUGH <<<\n")
        
        return response
