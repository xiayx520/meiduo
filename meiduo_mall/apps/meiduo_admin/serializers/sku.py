from apps.goods.models import SKU
from rest_framework.serializers import ModelSerializer


class SKUModelSerializer(ModelSerializer):

    class Meta:
        model = SKU
        fields = '__all__'
