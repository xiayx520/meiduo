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
