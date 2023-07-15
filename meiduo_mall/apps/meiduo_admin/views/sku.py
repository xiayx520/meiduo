from rest_framework.viewsets import ModelViewSet
from apps.goods.models import SKU
from apps.meiduo_admin.utils import PageNum
from apps.meiduo_admin.serializers.sku import SKUModelSerializer


class SKUModelViewSet(ModelViewSet):

    def get_queryset(self):
        keyword = self.request.query_params.get('keyword')
        if keyword is '' or keyword is None:
            return SKU.objects.all()
        else:
            return SKU.objects.filter(name__contains=keyword)

    serializer_class = SKUModelSerializer
    pagination_class = PageNum

