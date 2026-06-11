from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.decorators import api_view
import rest_framework.status as stat
from django.contrib.auth import authenticate,login,logout
from .serializer import RegisterSerializer
from .models import User
from django.views.decorators.csrf import csrf_exempt
@csrf_exempt
@api_view(['POST'])

def register(request):
    serializer=RegisterSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response({'message':'User created successfully'},status=stat.HTTP_201_CREATED)
    else:
        return Response(serializer.errors,)
@csrf_exempt
@api_view(['POST'])
def login_(request):
    data=request.data
    user=authenticate(
        username=data.get('username'),
        password=data.get('password')
    )
    if user:
        login(request,user)
        return Response({'message':'Login successful','role':user.role},status=stat.HTTP_200_OK)
    else:
        return Response({'message':'Invalid Credentials'},status=stat.HTTP_400_BAD_REQUEST)
@api_view(['POST','GET'])
def logout_(request):
    logout(request)
    return Response({'message':'Logged out'},status=stat.HTTP_200_OK)

@api_view(['GET'])
def profile(request):
    user=request.user
    if not user.is_authenticated:
        return Response({'message':'Not Authenticated'},status=stat.HTTP_401_UNAUTHORIZED)
    else:
        return Response({'username':user.username,'email':user.email,'role':user.role},status=stat.HTTP_200_OK)
