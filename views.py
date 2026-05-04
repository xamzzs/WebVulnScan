import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .scanner_logic import scan_xss

@csrf_exempt
@require_http_methods(["POST"])
def initiate_scan(request):
    """
    Django view to handle scan requests.
    Receives a POST request with JSON containing the target URL.
    Calls the XSS scanner and returns the ML prediction.
    """
    try:
        data = json.loads(request.body)
        target_url = data.get('target_url')
        
        if not target_url:
            return JsonResponse({'error': 'target_url is required'}, status=400)
        
        # Call the lightweight ML scanner logic
        scan_results = scan_xss(target_url)
        
        return JsonResponse({
            'message': 'Scan completed successfully',
            'results': scan_results
        }, status=200)
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON format'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)