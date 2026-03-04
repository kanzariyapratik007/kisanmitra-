from .models import Language

def site_settings(request):
    return {
        'site_name': 'KisanMitra',
        'current_language': request.session.get('django_language', 'en'),
        'languages': Language.objects.filter(is_active=True),
    }