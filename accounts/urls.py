from django.urls import path
from .views import *
urlpatterns=[
    path('register/',register),
    path('login_/',login_),
    path('logout_/',logout_),
    path('profile/',profile)
]