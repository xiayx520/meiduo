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
        fields = '__all__'  # ['id', 'username', 'mobile', 'email']
        extra_kwargs = {
            'password': {
                'write_only': True
            }
        }

    def create(self, validated_data):
        # 父类调用实现
        user = super().create(validated_data)
        # 补齐缺失内容
        user.set_password(validated_data.get('password'))
        user.is_staff = True
        user.save()
        return user

    def update(self, instance, validated_data):
        # 父类调用实现
        super().update(instance, validated_data)
        # 获取密码,并进行判断是否用户修改了密码
        password = validated_data.get('password')
        if password is not None:
            instance.set_password(password)
            instance.save()
        return instance

