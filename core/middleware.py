class LanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if 'django_language' not in request.session:
            request.session['django_language'] = 'en'
        response = self.get_response(request)
        return response