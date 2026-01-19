from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'terminal-input'

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'terminal-input'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'terminal-input'}))

class MessageForm(forms.Form):
    message = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'terminal-input',
        'rows': 2,
        'placeholder': '> Enter message...'
    }))

class ThemeForm(forms.Form):
    THEME_CHOICES = [
        ('dark', 'Dark'),
        ('black', 'Black'),
    ]
    COLOR_CHOICES = [
        ('#00ff00', 'Green'),
        ('#00ffff', 'Cyan'),
        ('#ff00ff', 'Magenta'),
        ('#ffff00', 'Yellow'),
        ('#ff6600', 'Orange'),
        ('#ffffff', 'White'),
        ('#ff0000', 'Red'),
    ]
    
    theme = forms.ChoiceField(choices=THEME_CHOICES, widget=forms.Select(attrs={'class': 'terminal-select'}))
    text_color = forms.ChoiceField(choices=COLOR_CHOICES, widget=forms.Select(attrs={'class': 'terminal-select'}))
