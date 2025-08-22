from django import forms
from .models import Message
from .models import Profile
from django.contrib.auth.models import User

class MessageForm(forms.ModelForm):
    content = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Xabar yozing...'}),
        label=""
    )

    class Meta:
        model = Message
        fields = ['content']

# Foydalanuvchi username ni tahrirlash uchun
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['profile_image']
