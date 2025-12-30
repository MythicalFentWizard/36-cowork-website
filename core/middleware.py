class ContentSecurityPolicyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Policy:
        # default-src 'self'
        # script-src 'self' 'unsafe-inline' (Need for some legacy JS, but aiming to remove)
        # style-src 'self' 'unsafe-inline' (For dynamic styles/fonts)
        # font-src 'self' data: https://cdn.jsdelivr.net (Allowed CDN)
        # img-src 'self' data:
        # connect-src 'self'
        
        # Note: 'unsafe-inline' is risky but often needed for legacy apps. 
        # We will try to be as strict as possible while keeping the app working.
        
        csp_policy = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "font-src 'self' data: https://cdn.jsdelivr.net; "
            "img-src 'self' data:; "
            "connect-src 'self';"
        )
        
        response['Content-Security-Policy'] = csp_policy
        return response
