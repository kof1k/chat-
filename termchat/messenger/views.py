from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from .models import UserProfile, ChatRoom, Message
from .forms import RegisterForm, LoginForm, MessageForm, ThemeForm

def register_view(request):
    if request.user.is_authenticated:
        return redirect('chat_list')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, '> Registration successful. Welcome to TermChat.')
            return redirect('chat_list')
    else:
        form = RegisterForm()
    return render(request, 'messenger/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('chat_list')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                messages.success(request, '> Login successful.')
                return redirect('chat_list')
            else:
                messages.error(request, '> ERROR: Invalid credentials.')
    else:
        form = LoginForm()
    return render(request, 'messenger/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, '> Session terminated.')
    return redirect('login')

@login_required
def chat_list_view(request):
    rooms = request.user.chat_rooms.all()
    all_users = User.objects.exclude(id=request.user.id)
    
    if request.method == 'POST':
        room_name = request.POST.get('room_name')
        if room_name:
            room, created = ChatRoom.objects.get_or_create(name=room_name)
            room.participants.add(request.user)
            return redirect('chat_room', room_id=room.id)
    
    return render(request, 'messenger/chat_list.html', {
        'rooms': rooms,
        'all_users': all_users
    })

@login_required
def start_dm(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    if other_user == request.user:
        return redirect('chat_list')
    
    usernames = sorted([request.user.username, other_user.username])
    room_name = f"dm_{usernames[0]}_{usernames[1]}"
    
    room, created = ChatRoom.objects.get_or_create(name=room_name)
    room.participants.add(request.user, other_user)
    
    return redirect('chat_room', room_id=room.id)

@login_required
def chat_room_view(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)
    
    if request.user not in room.participants.all():
        room.participants.add(request.user)
    
    if request.method == 'POST':
        content = request.POST.get('message')
        if content:
            msg = Message(room=room, sender=request.user)
            msg.encrypt_message(content)
            msg.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'ok'})
            return redirect('chat_room', room_id=room.id)
    
    all_messages = room.messages.all()
    decrypted_messages = []
    for msg in all_messages:
        decrypted_messages.append({
            'sender': msg.sender.username,
            'content': msg.decrypt_message(),
            'timestamp': msg.timestamp,
            'is_mine': msg.sender == request.user
        })
    
    return render(request, 'messenger/chat_room.html', {
        'room': room,
        'messages': decrypted_messages
    })

@login_required
def get_messages(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id)
    all_messages = room.messages.all()
    decrypted_messages = []
    for msg in all_messages:
        decrypted_messages.append({
            'sender': msg.sender.username,
            'content': msg.decrypt_message(),
            'timestamp': msg.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'is_mine': msg.sender == request.user
        })
    return JsonResponse({'messages': decrypted_messages})

@login_required
def settings_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = ThemeForm(request.POST)
        if form.is_valid():
            profile.theme = form.cleaned_data['theme']
            profile.text_color = form.cleaned_data['text_color']
            profile.save()
            messages.success(request, '> Settings updated.')
            return redirect('settings')
    else:
        form = ThemeForm(initial={
            'theme': profile.theme,
            'text_color': profile.text_color
        })
    
    return render(request, 'messenger/settings.html', {'form': form, 'profile': profile})

def get_theme(request):
    if request.user.is_authenticated:
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        return JsonResponse({
            'theme': profile.theme,
            'text_color': profile.text_color
        })
    return JsonResponse({'theme': 'dark', 'text_color': '#00ff00'})
