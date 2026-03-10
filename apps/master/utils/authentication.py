# authentication.py
import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from apps.users.models import User

class CustomerJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        print(auth_header)

        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ')[1]

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            
            # Add this check to block refresh tokens from acting as access tokens
            if payload.get('type') != 'access':
                raise AuthenticationFailed('Invalid token type. Please use an access token.')

            customer = User.objects.get(id=payload['customer_id'])
            
            if not customer.is_active:
                raise AuthenticationFailed('Account is inactive')
                
        except (jwt.ExpiredSignatureError, jwt.DecodeError, User.DoesNotExist):
            raise AuthenticationFailed('Invalid or expired token')

        # DRF will now attach your custom user to `request.user`
        return (customer, token)