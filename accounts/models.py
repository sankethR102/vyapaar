from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    role_choices=(('customer', 'Customer'),('seller','Seller'))
    role=models.CharField( max_length=10,choices=role_choices,default='customer')