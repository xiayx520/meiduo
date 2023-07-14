from apps.goods.models import SKUImage
from rest_framework import serializers


class ImageModelSerializer(serializers.ModelSerializer):

    class Meta:
        model = SKUImage
        fields = '__all__'
