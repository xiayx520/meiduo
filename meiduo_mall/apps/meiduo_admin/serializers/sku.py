from apps.goods.models import SKU, SPUSpecification, SpecificationOption
from rest_framework.serializers import ModelSerializer
from apps.goods.models import GoodsCategory, SKUSpecification
from rest_framework import serializers


class SKUSpecificationModelSerializer(ModelSerializer):
    spec_id = serializers.IntegerField()
    option_id = serializers.IntegerField()

    class Meta:
        model = SKUSpecification
        fields = ['spec_id', 'option_id']


class SKUModelSerializer(ModelSerializer):
    """
    Q1.外键中spu和category的数据前端是以 category_id和spu_id的形式传递的所以我们的序列化器要改变
        spu_id=serializers.IntegerField()
        category_id=serializers.IntegerField()
    Q2.我们通过添加spu_id和category_id能接收前端的数据,
        但是并没有改变系统自动生成的spu和category 这2个字段必传的选项
        如何去解决呢???
        ①改为required=False
        ❷为了配合查询数据的展示我们重写spu和category这2个字段
            spu=serializers.StringRelatedField()
            category=serializers.StringRelatedField()
            新的疑问!!!默认的字段是 required=True
            StringRelatedField本质是什么???
            本质是获取关联模型的__str__里的数据
    Q3.sku的规格和规格选项没有保存以及问题分析
        validated data其实是等于 我们序列化器通过字段验证的数据
        验证数据其实是等于我们序列化器通过字段验证的数据
        当前我们在序列化器中并没有定义specs 所以validated data 里没有specs
        当前我们在序列化器中并没有定义规范所以验证数据里没有规范
        我们想要获取specs 有至少2种方法
        我们想要获取规范有至少2种方法
        1.添加specs字段
        1。添加规范字段
        2.通过断点我们发现 self. context[ 'request'] 可以获取当前的请求对象。
        2。通过断点我们发现Self.上下文[‘请求’]可以获取当前的请求对象。
    Q4,默认情况下，嵌套串行器是只读的。如果要支持对嵌套序列化器字段的写操作，
        则需要创建create()和/或update()方法，以明确指定应如何保存子关系。
    """
    spu_id = serializers.IntegerField()
    category_id = serializers.IntegerField()

    spu = serializers.StringRelatedField(required=False)
    # 本质是获取关联模型的__str__里的数据
    category = serializers.StringRelatedField()

    specs = SKUSpecificationModelSerializer(many=True)

    class Meta:
        model = SKU
        fields = '__all__'

    def create(self, validated_data):
        # 保存sku和sku规格。规格选项
        # 1.把规格和规格选项单独获取出来
        specs = validated_data.pop('specs')
        from django.db import transaction

        with transaction.atomic():
            # 事务的开始点
            save_point = transaction.savepoint()
            try:
                # 2.先保存sku数据
                sku = SKU.objects.create(**validated_data)
                # 3.对规格和规格选项进行遍历保存
                for spec in specs:
                    SKUSpecification.objects.create(sku=sku, **spec)
            except Exception:
                # 事务的回滚点
                transaction.savepoint_rollback(save_point)
            else:
                # 事务的提交点
                transaction.savepoint_commit(save_point)
        return sku

    def update(self, instance, validated_data):
        # 1.pop规格和规格选项数据
        specs = validated_data.pop('specs')
        from django.db import transaction
        with transaction.atomic():
            # 开启事务
            save_point = transaction.savepoint()
            try:
                # 2.根新sku数据
                super().update(instance, validated_data)
                # 3.更新规格和和规格选项
                for spec in specs:
                    SKUSpecification.objects.filter(sku=instance,
                                                    spec_id=spec.get('spec_id')).\
                        update(option_id=spec.get('option_id'))
            except Exception:
                # 事务的回滚点
                transaction.savepoint_rollback(save_point)
            else:
                # 事务的提交点
                transaction.savepoint_commit(save_point)
        return instance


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


from apps.orders.models import OrderInfo, OrderGoods


class SKUSerializer(ModelSerializer):
    default_image = serializers.ImageField()
    default_image_url = default_image

    class Meta:
        model = SKU
        fields = ['name', 'default_image', 'default_image_url']


class OrderGoodsModelSerializer(ModelSerializer):
    sku = SKUSerializer()

    class Meta:
        model = OrderGoods
        fields = ['count', 'price', 'sku']


class OrderInfoModelSerializer(ModelSerializer):
    skus = OrderGoodsModelSerializer(many=True)
    user = serializers.StringRelatedField()
    order_id = serializers.CharField()

    class Meta:
        model = OrderInfo
        fields = ['order_id', 'user', 'total_count', 'total_amount',
                  'freight', 'pay_method', 'status',
                  'create_time', 'skus']


class OrderUpdateSerializer(ModelSerializer):

    class Meta:
        model = OrderInfo
        fields = ['order_id', 'status']


class SPUListModelSerializer(ModelSerializer):
    brand = serializers.StringRelatedField()
    brand_id = serializers.IntegerField()
    category1_id = serializers.IntegerField()
    category2_id = serializers.IntegerField()
    category3_id = serializers.IntegerField()

    class Meta:
        model = SPU
        fields = ["id", "name", "brand", "brand_id",
                  "category1_id", "category2_id", "category3_id",
                  "sales", "comments", "desc_detail", "desc_pack", "desc_service"]


from apps.goods.models import Brand


class SPUBrandModelSerializer(ModelSerializer):

    class Meta:
        model = Brand
        fields = ['id', 'name']


from apps.goods.models import GoodsCategory


class SPUCategoryModelSerializer(ModelSerializer):

    class Meta:
        model = GoodsCategory
        fields = ['id', 'name']


class SPUOptionsModelSerializer(ModelSerializer):
    spec_id = serializers.IntegerField()
    spec = serializers.StringRelatedField()

    class Meta:
        model = SpecificationOption
        fields = ['id', 'value', 'spec', 'spec_id']


class SPUSpecListModelSerializer(ModelSerializer):

    class Meta:
        model = SPUSpecification
        fields = ['id', 'name']


class GoodsSpecsSerializer(ModelSerializer):
    spu_id = serializers.IntegerField()
    spu = serializers.StringRelatedField()

    class Meta:
        model = SPUSpecification
        fields = ['id', 'name', 'spu', 'spu_id']


class GoodsBrandsModelSerializer(ModelSerializer):

    class Meta:
        model = Brand
        fields = [ "id", "name", "logo", "first_letter"]

    def update(self, instance, validated_data):
        """
        # 1.创建Fdfs客户端
        # 2.上传图片
        # 3.根据上传结果进行判断，获取新图片的file id
        # 4.更新模型的logo数据
        """
        # 获取图片二进制流
        image_data = validated_data.get('logo').read()
        # 1.创建Fdfs客户端
        from fdfs_client.client import Fdfs_client
        client = Fdfs_client('utils/fastdfs/client.conf')
        # 2.上传图片
        result = client.upload_by_buffer(image_data)
        # 3.根据上传结果进行判断，获取新图片的file id
        if result['Status'] != 'Upload successed.':
            raise serializers.ValidationError('图片上传失败')
        file_id = result.get('Remote file_id')
        # 4.更新模型的logo数据
        instance.name = validated_data.get('name', instance.name)
        instance.logo = file_id
        instance.first_letter = validated_data.get('first_letter', instance.first_letter)
        instance.save()
        return instance

    def create(self, validated_data):
        """
        1.创建Fdfs客户端
        2.上传图片
        3.根据上传结果进行判断，获取新图片的file id
        4.创建模型的logo数据
        """
        image_data = validated_data.get('logo').read()
        from fdfs_client.client import Fdfs_client
        client = Fdfs_client('utils/fastdfs/client.conf')
        result = client.upload_by_buffer(image_data)
        if result['Status'] != 'Upload successed.':
            raise serializers.ValidationError('图片上传失败')
        file_id = result.get('Remote file_id')
        brand = Brand.objects.create(
            name=validated_data.get('name'),
            logo=file_id,
            first_letter=validated_data.get('first_letter')
        )
        return brand


from apps.goods.models import GoodsChannel


class GoodsChannelsModelSerializer(ModelSerializer):
    group_id = serializers.IntegerField()
    group = serializers.StringRelatedField()
    category_id = serializers.IntegerField()
    category = serializers.StringRelatedField()

    class Meta:
        model = GoodsChannel
        fields = ['id', 'group_id', 'group',
                  'category_id', 'category', 'url', 'sequence']


from apps.goods.models import GoodsChannelGroup


class GoodsChannelTypesListSerializer(ModelSerializer):

    class Meta:
        model = GoodsChannelGroup
        fields = ['id', 'name']


class GoodsCategoriesListSerializer(ModelSerializer):

    class Meta:
        model = GoodsCategory
        fields = ['id', 'name']

