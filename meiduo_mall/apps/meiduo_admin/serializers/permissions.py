from rest_framework import serializers
from django.contrib.auth.models import Permission, Group


# 权限
class PermissionModelSerializer(serializers.ModelSerializer):

    class Meta:
        model = Permission
        fields = '__all__'


from django.contrib.auth.models import ContentType


class ContentTypeModelSerializer(serializers.ModelSerializer):

    class Meta:
        model = ContentType
        fields = ['name', 'id']


class GropModelSerializer(serializers.ModelSerializer):

    class Meta:
        model = Group
        fields = '__all__'


from apps.users.models import User


class AdminModelSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['id', 'username', 'mobile', 'email']
