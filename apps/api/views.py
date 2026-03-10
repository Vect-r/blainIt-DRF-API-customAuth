import random
from django.core.cache import cache
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.users.models import User
from apps.master.utils.token import generate_token
import jwt
from django.conf import settings

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .serializers import UserProfileSerializer
from apps.master.utils.authentication import CustomerJWTAuthentication

class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    # Enforce your custom JWT authentication
    authentication_classes = [CustomerJWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    # Crucial for accepting the 'profile' image file upload
    parser_classes = [MultiPartParser, FormParser] 

    def get_object(self):
        # request.user is populated by your CustomerJWTAuthentication class 
        # based on the decoded token payload.
        return self.request.user

class SendOTPView(APIView):
    def post(self, request):
        phone = request.data.get('phone')
        if not phone:
            return Response({"error": "Phone is required"}, status=status.HTTP_400_BAD_REQUEST)

        otp = str(random.randint(100000, 999999))
        cache.set(f"otp_{phone}", otp, timeout=300)

        print(f"Mock SMS - OTP for {phone} is {otp}")
        return Response({"message": "OTP sent successfully"}, status=status.HTTP_200_OK)
    

class VerifyOTPView(APIView):
    def post(self, request):
        phone = request.data.get('phone')
        user_otp = request.data.get('otp')

        cached_otp = cache.get(f"otp_{phone}")

        if cached_otp and cached_otp == user_otp:
            customer, created = User.objects.get_or_create(phone=phone)
            cache.delete(f"otp_{phone}")

            # Generate BOTH tokens
            access_token, refresh_token = generate_token(customer)

            return Response({
                "access": access_token,
                "refresh": refresh_token,
                "is_new_user": created,
                "customer_id": customer.id
            }, status=status.HTTP_200_OK)
            
        return Response({"error": "Invalid or expired OTP"}, status=status.HTTP_400_BAD_REQUEST)
    

class RefreshTokenView(APIView):
    def post(self, request):
        refresh_token = request.data.get('refresh')
        
        if not refresh_token:
            return Response({"error": "Refresh token is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Decode the refresh token
            payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=['HS256'])
            
            # CRITICAL: Ensure this is actually a refresh token
            if payload.get('type') != 'refresh':
                return Response({"error": "Invalid token type"}, status=status.HTTP_401_UNAUTHORIZED)
                
            # Verify the user still exists and is active
            customer = User.objects.get(id=payload['customer_id'])
            if not customer.isActive:
                return Response({"error": "Account is inactive"}, status=status.HTTP_401_UNAUTHORIZED)

            # Generate a fresh set of tokens
            new_access_token, _ = generate_token(customer) 

            # Return the new access token. 
            # Note: You can also return a new refresh token here (known as Refresh Token Rotation) if you want higher security.
            return Response({
                "access": new_access_token
            }, status=status.HTTP_200_OK)

        except jwt.ExpiredSignatureError:
            return Response({"error": "Refresh token expired. Please log in again."}, status=status.HTTP_401_UNAUTHORIZED)
        except (jwt.DecodeError, User.DoesNotExist):
            return Response({"error": "Invalid refresh token"}, status=status.HTTP_401_UNAUTHORIZED)