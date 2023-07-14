from rest_framework.viewsets import ModelViewSet
from apps.goods.models import SKUImage
from apps.meiduo_admin.utils import PageNum
from apps.meiduo_admin.serializers.images import ImageModelSerializer, SKUSerializer


class ImageView(ModelViewSet):
    queryset = SKUImage.objects.all()
    serializer_class = ImageModelSerializer
    pagination_class = PageNum


from rest_framework.generics import GenericAPIView
from rest_framework.mixins import ListModelMixin
from apps.goods.models import SKU
from rest_framework.response import Response


class SKUView(ListModelMixin, GenericAPIView):
    queryset = SKU.objects.all()

    serializer_class = SKUSerializer

    def get(self, request):
        # skus = self.get_queryset()
        # serializer = self.get_serializer(skus, many=True)
        # return Response(serializer.data)
        return self.list(request)