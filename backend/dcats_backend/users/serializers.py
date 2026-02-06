# type: ignore

from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'password', 'two_factor_enabled', 'last_login_ip', 'is_locked', 'date_joined', 'last_login')
        extra_kwargs = {
            'password': {'write_only': True},
            'two_factor_enabled': {'read_only': True}
        }

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user



