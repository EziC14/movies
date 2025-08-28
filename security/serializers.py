from rest_framework import serializers

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True)

class RegisterSerializer(serializers.Serializer):
    first_name = serializers.CharField(required=True)
    second_name = serializers.CharField(required=False, allow_blank=True)
    surname = serializers.CharField(required=True)
    second_surname = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    document_type = serializers.CharField(required=True)
    document_number = serializers.CharField(required=True)
