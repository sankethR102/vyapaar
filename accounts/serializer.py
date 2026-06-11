from rest_framework import serializers
from .models import User

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['username','email','password','role']
    def create(self,validated_data):
        print("mein serializer hoon !!!!!")
        user=User.objects.create_user(
            username=validated_data.get('username'),
            password=validated_data.get('password'),
            email=validated_data.get('email'),
            role=validated_data.get('role'))
        return user
