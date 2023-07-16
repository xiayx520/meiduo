from apps.goods.models import SKU
from rest_framework.serializers import ModelSerializer
from apps.goods.models import GoodsCategory


class SKUModelSerializer(ModelSerializer):

    class Meta:
        model = SKU
        fields = '__all__'


# 三级分类
class SKUCategorySerializer(ModelSerializer):

    class Meta:
        model = GoodsCategory
        fields = ['name', 'id']


# SPU数据获取
from apps.goods.models import SPU


class SPUModelSerializer(ModelSerializer):

    class Meta:
        model = SPU
        fields = ['name', 'id']
