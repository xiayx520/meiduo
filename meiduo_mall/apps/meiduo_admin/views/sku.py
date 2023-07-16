from rest_framework.viewsets import ModelViewSet
from apps.goods.models import SKU, GoodsCategory
from apps.meiduo_admin.utils import PageNum
from apps.meiduo_admin.serializers.sku import SKUModelSerializer, SKUCategorySerializer, SPUModelSerializer
from rest_framework.generics import ListAPIView


class SKUModelViewSet(ModelViewSet):

    def get_queryset(self):
        keyword = self.request.query_params.get('keyword')
        if keyword == '' or keyword is None:
            return SKU.objects.all()
        else:
            return SKU.objects.filter(name__contains=keyword)

    serializer_class = SKUModelSerializer
    pagination_class = PageNum


# 三级分类
class SKUCategoriesView(ListAPIView):

    queryset = GoodsCategory.objects.filter(subs=None)
    serializer_class = SKUCategorySerializer


# SPU数据
from apps.goods.models import SPU


class SPUListAPIView(ListAPIView):

    queryset = SPU.objects.all()

    serializer_class = SPUModelSerializer
