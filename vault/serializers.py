from rest_framework import serializers
from .models import SecureNote
from django.contrib.auth.models import User

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecureNote
        fields = ['id', 'title', 'content', 'created_at', 'is_encrypted']
        read_only_fields = ['user', 'created_at']

    # TODO: can expand on this later or use bleach
    def validate_title(self, value):
        if '<script>' in value.lower():
            raise serializers.ValidationError("not_allowed")
        return value

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, min_length=8, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm']

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "رمز عبور و تکرار آن مطابقت ندارند."})

        # check pass strength
        password = attrs['password']
        if not any(char.isdigit() for char in password):
            raise serializers.ValidationError({"password": "رمز عبور باید حداقل یک عدد داشته باشد."})
        if not any(char.isalpha() for char in password):
            raise serializers.ValidationError({"password": "رمز عبور باید حداقل یک حرف داشته باشد."})

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user