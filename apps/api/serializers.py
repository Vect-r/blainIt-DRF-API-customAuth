# serializers.py
from rest_framework import serializers
from apps.users.models import User

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'phone', 'username', 'email', 'bio', 'profile', 'created_at', 'updated_at')
        # Prevent the user from modifying these fields via this endpoint
        read_only_fields = ('id', 'phone', 'created_at', 'updated_at')