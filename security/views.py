from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.serializers import TokenVerifySerializer
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import AccessToken
import re
from .models import UserProfile


class UserLoginView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        username = request.data.get('username', None)
        password = request.data.get('password', None)

        errors = {}
        if username is None:
            errors["username"] = "Campo requerido"
        if password is None:
            errors["password"] = "Campo requerido"

        if len(errors.keys()) > 0:
            return Response({"status": "ERROR", "message": errors}, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=username, password=password)
        if user is None:
            return Response({
                "status": "ERROR", 
                "message": "El usuario o contraseña son incorrectos"
            }, status=status.HTTP_401_UNAUTHORIZED)

        model = UserProfile.objects.select_related('user').get(email=username)
        
        try:
            refresh = RefreshToken.for_user(user)

            user_info = {
                'id': model.uuid if model and model.uuid else "",
                'name': model.complete_name(),
                'email': model.email,
                'phone': model.phone,
                'rol': 'ADM'
            }
            
            return Response({
                'confirmation': 'Autenticación exitosa',
                'user': user_info,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            })
        except Exception as e:
            return Response({
                'status': 'ERROR', 
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class VerifyView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request, *args, **kwargs):
        serializer = TokenVerifySerializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
            access_token_obj = AccessToken(request.data['token'])
            user_id = access_token_obj['user_id']
            user = User.objects.get(id=user_id)

            model = UserProfile.objects.select_related('user').get(user=user)
                
            if model:
                user_info = {
                    'id': model.uuid if model and model.uuid else "",
                    'name': user.first_name,
                    'lastname': user.last_name,
                    'username': user.username,
                    'email': model.email,
                    'phone': model.phone,
                    'rol': 'ADM'
                }
                # Respuesta con confirmación de autenticación y tokens
            return Response({
                'user': user_info,
                'access': request.data['token'],
            })
        except TokenError as e:
            return Response({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        
class UserRegister(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        first_name = request.data.get('first_name')
        second_name = request.data.get('second_name')
        surname = request.data.get('surname')
        second_surname = request.data.get('second_surname')
        password = request.data.get('password')
        email = request.data.get('email')
        document_type = request.data.get('document_type')
        document_number = request.data.get('document_number')

        required_fields = {
            'password': 'contraseña',
            'email': 'email',
            'first_name': 'nombre',
            'surname': 'apellido',
            'second_surname': 'segundo apellido',
            'document_type': 'tipo de documento',
            'document_number': 'número de documento',
        }
        
        for field, field_name in required_fields.items():
            if not locals()[field]:
                return Response(
                    {"status": "ERROR", "msg": f'El campo {field_name} es requerido'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return Response(
                {"status": "ERROR", "msg": 'El email no tiene un formato válido'},
                status=status.HTTP_400_BAD_REQUEST
            )

        existing_user = UserProfile.objects.filter(email=email).first()
        if existing_user:
            if not existing_user.is_active:
                return Response(
                    {"status": "ERROR", "msg": 'Existe un usuario con el email ingresado, pero no está verificado', 'verify': False},
                    status=status.HTTP_400_BAD_REQUEST
                )
            else:
                return Response(
                    {"status": "ERROR", "msg": 'El email ya está registrado, intente con otro o inicie sesión'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if User.objects.filter(email=email).exists():
            return Response(
                {"status": "ERROR", "msg": 'El email ya está registrado en el sistema'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.create_user(
                username=email,
                password=password,
                first_name=first_name,
                last_name=surname,
                email=email
            )
            user.save()

            

            user_profile = UserProfile.objects.create(
                first_name=first_name,
                second_name=second_name,
                surname=surname,
                second_surname=second_surname,
                document_type=document_type,
                document_number=document_number,
                email=email,
                user=user
            )

            refresh = RefreshToken.for_user(user)

            return Response({
                'status': 'OK',
                'message': 'Usuario registrado exitosamente',
                'data': {
                    'name': user.first_name,
                    'lastname': user.last_name,
                    'username': user.username,
                    'email': user.email,
                    "token": str(refresh.access_token)
                }
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({
                'status': 'ERROR', 
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)