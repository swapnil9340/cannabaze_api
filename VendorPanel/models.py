from django.db import models
from phonenumber_field.modelfields import PhoneNumberField
class UserDetailsinPos(models.Model):
    MobileNo=PhoneNumberField(unique=True)
    Name=models.CharField(max_length=100)
