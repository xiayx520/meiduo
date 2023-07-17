from apps.goods.models import SKU, SPUSpecification, SpecificationOption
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


class OptionModelSerializer(ModelSerializer):
    class Meta:
        model = SpecificationOption
        fields = ['id', 'value']


# spu规格序列化器
class SpecsModelSerializer(ModelSerializer):
    options = OptionModelSerializer(many=True)

    class Meta:
        model = SPUSpecification
        fields = ['name', 'id', 'options']
