from django.db import models
import os
from apps.master.models import BaseClass

# Create your models here.
def profile_upload_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"user_{instance.id}.{ext}"
    return os.path.join("user-profiles", filename)

class User(BaseClass):
    # Added max_length and unique=True (crucial for looking them up during login)
    phone = models.CharField(max_length=15, unique=True, null=False, blank=False)
    
    # Made optional so the OTP view can auto-create the user without throwing a database error
    username = models.CharField(max_length=150, null=True, blank=True)
    email = models.EmailField(max_length=255, null=True, blank=True)
    
    is_active = models.BooleanField(default=True) # Defaulting to True so they can log in right away
    bio = models.TextField(max_length=200, blank=True)
    profile = models.ImageField(upload_to=profile_upload_path, default="defaults/user-avatar.svg")

    def is_authenticated(self):
        return True

    def __str__(self):
        return self.phone