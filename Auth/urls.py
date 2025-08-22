from django.urls import path
from .views import *

urlpatterns = [
    path('login/', login, name='login'),
    path('logout/', logout, name='logout'),
    path('register/', register, name='register'),
    path('profile/', profile, name='profile'),
    path("verify/<int:user_id>/", verify, name="verify"),
    path('verify/resend/<int:user_id>/', resend_code, name='resend_code'),
    path('<str:username>/', our_profile, name='our_profile'),
]
