from django.contrib.auth.models import Permission
from rest_framework.viewsets import ModelViewSet
from apps.meiduo_admin.utils import PageNum
from apps.meiduo_admin.serializers.permissions import PermissionModelSerializer, ContentTypeModelSerializer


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
