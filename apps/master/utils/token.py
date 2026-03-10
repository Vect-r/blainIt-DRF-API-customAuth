# utils.py
import jwt
from datetime import timedelta
from django.conf import settings
from django.utils import timezone

def generate_token(customer):
    access_payload = {
        'customer_id': str(customer.id), # Your custom string ID
        'type': 'access',
        'phone': customer.phone,
        'is_active': customer.is_active,
        'exp': timezone.now() + timedelta(days=7), # 7 day login
        'iat': timezone.now()
    }
    
    refresh_payload = {
        'customer_id': str(customer.id),
        'type': 'refresh', # Explicitly mark this as a refresh token
        'exp': timezone.now() + timedelta(days=7),
        'iat': timezone.now()
    }
    
    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm='HS256')
    refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm='HS256')
    
    return access_token, refresh_token