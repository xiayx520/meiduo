from rest_framework.viewsets import ModelViewSet
from apps.goods.models import SKUImage
from apps.meiduo_admin.utils import PageNum
from apps.meiduo_admin.serializers.images import ImageModelSerializer, SKUSerializer
from rest_framework import status


class ImageView(ModelViewSet):
    queryset = SKUImage.objects.all()
    serializer_class = ImageModelSerializer
    pagination_class = PageNum

    def create(self, request, *args, **kwargs):
        """
        1.接收数据
        2.验证数据
        3.保存数据(保存file id和sku_id)
            3.1创建Fdfs的客户端
            3.2 上传图片
            3.3根据上传的结果获取file_id
            3.4保存SKUImage
        4.返回响应
        """
        # 接受图片二进制流
        image = request.data.get('image')
        # read()方法来读取二进制图片流
        image_data = image.read()
        # 1.接收数据
        sku_id = request.data.get('sku')
        # 2.验证数据
        try:
            SKU.objects.get(id=sku_id)
        except Exception as e:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        # 3.保存数据(保存file_id和sku_id)
        #     3.1创建Fdfs的客户端
        from fdfs_client.client import Fdfs_client
        client = Fdfs_client('utils/fastdfs/client.conf')
        #     3.2 上传图片
        # 我们上传图片的二进制流因为客户端提交图片的时候 上传的图片是二进制流
        result = client.upload_by_buffer(image_data)
        """
        {'Remote file_id': 'group1/M00/00/00/wKjlhFsTgJ2AJvG_AAAyZgOTZN0850.jpg', 
        'Uploaded size': '12.00KB',
        'Local file name': '/home/python/Desktop/images/0.jpg', 
        'Storage IP': '192.168.229.132',
        'Group name': 'group1', 
        'Status': 'Upload successed.'}
        """
        #     3.3根据上传的结果获取file_id
        if result['Status'] != 'Upload successed.':
            return Response(status=status.HTTP_400_BAD_REQUEST)
        file_id = result.get('Remote file_id')
        #     3.4保存SKUImage
        new_image = SKUImage.objects.create(
            sku_id=sku_id,
            image=file_id
        )
        # 4.返回响应
        return Response({
            'id': new_image.id,
            'sku': sku_id,
            'image': new_image.image.url
        }, status=status.HTTP_201_CREATED)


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