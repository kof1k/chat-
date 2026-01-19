from django.db import models
from django.contrib.auth.models import User
from cryptography.fernet import Fernet
from django.conf import settings

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    theme = models.CharField(max_length=10, default='dark', choices=[('dark', 'Dark'), ('black', 'Black')])
    text_color = models.CharField(max_length=20, default='#00ff00')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

class ChatRoom(models.Model):
    name = models.CharField(max_length=100, unique=True)
    participants = models.ManyToManyField(User, related_name='chat_rooms')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Message(models.Model):
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    encrypted_content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    @staticmethod
    def get_cipher():
        key = settings.ENCRYPTION_KEY
        return Fernet(key)

    def encrypt_message(self, content):
        cipher = self.get_cipher()
        self.encrypted_content = cipher.encrypt(content.encode()).decode()

    def decrypt_message(self):
        try:
            cipher = self.get_cipher()
            return cipher.decrypt(self.encrypted_content.encode()).decode()
        except:
            return "[Encrypted Message - Unable to decrypt]"

    def __str__(self):
        return f"{self.sender.username}: {self.timestamp}"
