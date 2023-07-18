from django.contrib.auth.models import Permission, Group
from rest_framework.viewsets import ModelViewSet
from apps.meiduo_admin.utils import PageNum
from apps.meiduo_admin.serializers.permissions import PermissionModelSerializer, \
    ContentTypeModelSerializer, GropModelSerializer


# 权限
class PermissionModelView(ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionModelSerializer
    pagination_class = PageNum


from django.contrib.auth.models import ContentType
from rest_framework.generics import ListAPIView


class ContentTypeAPIView(ListAPIView):
    queryset = ContentType.objects.all()
    serializer_class = ContentTypeModelSerializer


class GropModelViewSet(ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GropModelSerializer
    pagination_class = PageNum


# 组新增权限数据的获取
class GropPermissionListAPIView(ListAPIView):
    queryset = Permission.objects.all()
    serializer_class = PermissionModelSerializer


# 管理员管理
from apps.users.models import User
from apps.meiduo_admin.serializers.permissions import AdminModelSerializer


class AdminUserModelViewSet(ModelViewSet):
    queryset = User.objects.filter(is_staff=True)
    serializer_class = AdminModelSerializer
    pagination_class = PageNum


# 获取所有组
class AdminSimpleListAPIView(ListAPIView):
    queryset = Group.objects.all()
    serializer_class = GropModelSerializer
