import random
from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from .models import *
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.utils import timezone
from .forms import MessageForm
from .models import *
from django.contrib.auth.decorators import login_required
from .forms import UserUpdateForm, ProfileUpdateForm
from datetime import timedelta

@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()  # Bu rasmni to'g'ri saqlaydi

            messages.success(request, "Profilingiz muvaffaqiyatli yangilandi!")
            return redirect("profile")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    # Online status
    now = timezone.now()
    last_activity = profile.last_activity or (now - timedelta(days=1))
    online = (now - last_activity) < timedelta(minutes=5)
    profile.last_activity = now
    profile.save(update_fields=['last_activity'])

    context = {
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": profile,
        "online": online,
        "status_color": "green" if online else "red",
        "status_text": "Online" if online else "Offline",
    }
    return render(request, "profile.html", context)

def login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_active:
                auth_login(request, user)
                messages.success(request, "Tizimga kirdingiz!")
                return redirect("home")
            else:
                messages.error(request, "Akkauntingiz aktiv emas!")
                return redirect("login")
        else:
            messages.error(request, "Login yoki parol xato!")
            return redirect("login")

    return render(request, 'login.html')

def logout(request):
    auth_logout(request)
    messages.success(request, "Hisobdan chiqdingiz!")
    return redirect("login")

def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        # Username va email tekshirish
        if User.objects.filter(username=username).exists():
            messages.error(request, "Bu username allaqachon band!")
            return redirect("register")
        if User.objects.filter(email=email).exists():
            messages.error(request, "Bu email allaqachon ishlatilgan!")
            return redirect("register")

        # User yaratish
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # Admin panelga kirishi kerak bo'lsa
        user.is_active = True
        user.save()


        # Tasdiqlash kodi yaratish
        code = str(random.randint(1000000, 9999999))
        VerificationCode.objects.create(user=user, code=code)

        # Email yuborish
        send_mail(
            subject="Ro‘yxatdan o‘tish tasdiqlash kodi",
            message=f"Sizning tasdiqlash kodingiz: {code}\n5 daqiqa ichida kiriting.",
            from_email="rpsgame700@gmail.com",
            recipient_list=[email],
        )

        messages.info(request, "Emailingizga tasdiqlash kodi yuborildi.")
        return redirect("verify", user_id=user.id)

    return render(request, 'register.html')

def verify(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "Foydalanuvchi topilmadi.")
        return redirect("register")

    if request.method == "POST":
        code = request.POST.get("code")
        try:
            verification = VerificationCode.objects.get(user=user)
        except VerificationCode.DoesNotExist:
            messages.error(request, "Kod topilmadi.")
            return redirect("verify", user_id=user.id)

        if verification.is_expired():
            messages.error(request, "Kod eskirgan! Qayta ro‘yxatdan o‘ting.")
            user.delete()
            return redirect("register")

        if verification.code == code:
            user.is_active = True
            user.save()
            verification.delete()
            messages.success(request, "Muvaffaqiyatli ro‘yxatdan o‘tdingiz!")
            return redirect("login")
        else:
            messages.error(request, "Kod noto‘g‘ri!")
            return redirect("verify", user_id=user.id)

    return render(request, "verify.html", {"user": user})

def resend_code(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, "Foydalanuvchi topilmadi.")
        return redirect("register")

    try:
        verification = VerificationCode.objects.get(user=user)
    except VerificationCode.DoesNotExist:
        # Yangi kod yaratish
        code = str(random.randint(1000000, 9999999))
        verification = VerificationCode.objects.create(user=user, code=code)

    # Kod eskirgan bo‘lsa yangisini yaratish
    if verification.is_expired():
        verification.delete()
        code = str(random.randint(1000000, 9999999))
        verification = VerificationCode.objects.create(user=user, code=code)
    else:
        code = verification.code  # hali eskirmagan kodni qayta yuborish

    send_mail(
        subject="Ro‘yxatdan o‘tish tasdiqlash kodi",
        message=f"Sizning tasdiqlash kodingiz: {code}\n5 daqiqa ichida kiriting.",
        from_email="rpsgame700@gmail.com",
        recipient_list=[user.email],
    )

    messages.success(request, "Tasdiqlash kodi qayta yuborildi.")
    return redirect("verify", user_id=user.id)


def our_profile(request , username):
    # Foydalanuvchini username orqali olish
    user_profile = get_object_or_404(User, username=username)

    # Profile modeli mavjud bo'lsa, uni olish yoki yaratish
    profile, created = Profile.objects.get_or_create(user=user_profile)

    # Agar POST bo'lsa, xabar yuborish
    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.receiver = user_profile
            message.save()
            messages.success(request, "Xabaringiz muvaffaqiyatli yuborildi!")
            return redirect('our_profile', username=username)
        else:
            messages.error(request, "Xabar yuborilmadi. Iltimos, qayta urinib ko‘ring.")
    else:
        form = MessageForm()

    context = {
        "user_profile": user_profile,
        "profile": profile,
        "form": form
    }
    return render(request, "ourprofile.html", context)