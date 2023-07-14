from rest_framework.viewsets import ModelViewSet
from apps.goods.models import SKUImage
from apps.meiduo_admin.utils import PageNum
from apps.meiduo_admin.serializers.images import ImageModelSerializer


class ImageView(ModelViewSet):
    queryset = SKUImage.objects.all()
    serializer_class = ImageModelSerializer
    pagination_class = PageNum
