from .models import UserProfile

def theme_context(request):
    if request.user.is_authenticated:
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        return {
            'user_theme': profile.theme,
            'user_text_color': profile.text_color
        }
    return {
        'user_theme': 'dark',
        'user_text_color': '#00ff00'
    }
