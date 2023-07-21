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


"""
需求: 
    当我们选择不同的spu的时候, 前端会发送axios请求，将spu_ _id发送给我们
    我们需要根据spu_ id查询商品SPU规格。
    还需要根据SPU规格获取对应的(规格)选项信息
        1. spu_id
        2. 获取商品SPU规格
        3.根据spu规格获取对应选项信息

"""
from rest_framework.views import APIView
from apps.goods.models import SPUSpecification, SpecificationOption
from apps.meiduo_admin.serializers.sku import SpecsModelSerializer
from rest_framework.response import Response


class SPUSpecAPIView(APIView):
    def get(self, request, spu_id):
        # 1. spu_id
        # 2. 获取商品SPU规格
        specs = SPUSpecification.objects.filter(spu_id=spu_id)
        # 3.根据spu规格获取对应选项信息
        serializer = SpecsModelSerializer(specs, many=True)
        return Response(serializer.data)


from apps.orders.models import OrderInfo, OrderGoods
from apps.meiduo_admin.serializers.sku import OrderInfoModelSerializer


class OrderInfoListAPIView(ListAPIView):
    def get_queryset(self):
        keyword = self.request.query_params.get('keyword')
        if keyword == '' or keyword is None:
            return OrderInfo.objects.all()
        else:
            return OrderInfo.objects.filter(order_id__contains=keyword)
    serializer_class = OrderInfoModelSerializer
    pagination_class = PageNum


class OrderInfoAPIView(APIView):
    def get(self, request, order_id):
        order = OrderInfo.objects.get(order_id=order_id)
        serializer = OrderInfoModelSerializer(order)
        return Response(serializer.data)


from apps.meiduo_admin.serializers.sku import OrderUpdateSerializer


class OrderUpdateView(APIView):
    def put(self, request, order_id):
        status = request.data.get('status')
        order = OrderInfo.objects.get(order_id=order_id)
        order.status = status
        order.save()
        serializer = OrderUpdateSerializer(order)
        return Response(serializer.data)


from apps.goods.models import SPU
from apps.meiduo_admin.serializers.sku import SPUListModelSerializer, SPUBrandModelSerializer


class SPUModelViewSet(ModelViewSet):
    queryset = SPU.objects.all()
    serializer_class = SPUListModelSerializer
    pagination_class = PageNum


from apps.meiduo_admin.serializers.sku import SPUBrandModelSerializer
from apps.goods.models import Brand


class SPUBrandListView(ListAPIView):
    queryset = Brand.objects.all()
    serializer_class = SPUBrandModelSerializer


from apps.goods.models import GoodsCategory
from apps.meiduo_admin.serializers.sku import SPUCategoryModelSerializer


class SPUCategoryListView(ListAPIView):
    queryset = GoodsCategory.objects.filter(parent_id=None)
    serializer_class = SPUCategoryModelSerializer


class SPUCategoriesView(ListAPIView):
    def get(self, request, category_id):
        categories = GoodsCategory.objects.filter(parent_id=category_id)
        serializer = SPUCategoryModelSerializer(categories, many=True)
        return Response(serializer.data)


from rest_framework.generics import RetrieveUpdateAPIView, RetrieveDestroyAPIView


class SPUUpdateView(RetrieveUpdateAPIView, RetrieveDestroyAPIView):
    queryset = SPU.objects.all()
    serializer_class = SPUListModelSerializer


from apps.meiduo_admin.serializers.sku import SPUOptionsModelSerializer


class SPUOptionsModelViewSet(ModelViewSet):
    queryset = SpecificationOption.objects.all()
    serializer_class = SPUOptionsModelSerializer
    pagination_class = PageNum


from apps.meiduo_admin.serializers.sku import SPUSpecListModelSerializer


class SPUSpecListView(ListAPIView):
    queryset = SPUSpecification.objects.all()
    serializer_class = SPUSpecListModelSerializer


class SPUOptionsUpdateView(RetrieveUpdateAPIView, RetrieveDestroyAPIView):
    queryset = SpecificationOption.objects.all()
    serializer_class = SPUOptionsModelSerializer


from apps.meiduo_admin.serializers.sku import GoodsSpecsSerializer


class GoodsSpecsViewSet(ModelViewSet):
    queryset = SPUSpecification.objects.all()
    serializer_class = GoodsSpecsSerializer
    pagination_class = PageNum


from apps.meiduo_admin.serializers.sku import GoodsBrandsModelSerializer


class GoodsBrandsModelViewSet(ModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = GoodsBrandsModelSerializer
    pagination_class = PageNum


from apps.goods.models import GoodsChannel
from apps.meiduo_admin.serializers.sku import GoodsChannelsModelSerializer


class GoodsChannelsModelViewSet(ModelViewSet):
    queryset = GoodsChannel.objects.all()
    serializer_class = GoodsChannelsModelSerializer
    pagination_class = PageNum


from apps.goods.models import GoodsChannelGroup
from apps.meiduo_admin.serializers.sku import GoodsChannelTypesListSerializer, GoodsCategoriesListSerializer


class GoodsChannelTypesListAPIView(ListAPIView):
    queryset = GoodsChannelGroup.objects.all()
    serializer_class = GoodsChannelTypesListSerializer


class GoodsCategoriesListAPIView(ListAPIView):
    queryset = GoodsCategory.objects.all()
    serializer_class = GoodsCategoriesListSerializer
