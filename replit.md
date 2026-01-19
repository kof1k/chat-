# TermChat - Terminal-Style Messenger

## Overview
TermChat is a terminal-styled encrypted messaging application built with Django. It features user authentication, encrypted messages, and customizable themes.

## Features
- User registration and authentication
- End-to-end message encryption using Fernet (symmetric encryption)
- Dark and Black theme switching
- Customizable text colors (green, cyan, magenta, yellow, orange, white, red)
- Real-time message updates
- Chat rooms/channels

## Tech Stack
- Django 5.2
- SQLite database
- Cryptography library (Fernet encryption)
- Vanilla JavaScript for frontend interactivity

## Project Structure
```
termchat/
├── messenger/          # Main app
│   ├── models.py       # UserProfile, ChatRoom, Message (encrypted)
│   ├── views.py        # Auth and chat views
│   ├── forms.py        # Registration, login, theme forms
│   └── urls.py         # URL routing
├── templates/
│   └── messenger/      # HTML templates
├── static/
│   ├── css/            # Terminal-style CSS
│   └── js/             # Theme and chat functionality
└── settings.py         # Django settings
```

## Environment Variables
- `ENCRYPTION_KEY` - Fernet encryption key for message encryption
- `SECRET_KEY` - Django secret key (optional, has default)

## Running the App
```bash
python manage.py runserver 0.0.0.0:5000
```

## Recent Changes
- January 19, 2026: Initial setup with authentication, encryption, and theming
