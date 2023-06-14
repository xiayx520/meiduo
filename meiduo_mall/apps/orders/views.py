
from django.http import JsonResponse
from django.shortcuts import render


# Create your views here.

"""
前端：             发送一个axios请求来获取地址信息和购物车中选中商品的信息
后端:
    请求:             必须是登录用户才可以访问
    业务逻辑:          地址信息，购物车中选中商品的信息
    响应:             JSON 
    路由:             GET             orders/settlement/
    步骤:
        1.获取用户信息
        2.地址信息.
            2.1查询用户的地址信息[Address ,Address,...]
            2.2将对象数据转换为字典數据
        3.购物车中选中商品的信息
            3.1连接redis
            3.2 hash    {sku_ _id: count, sku_ id:count}
            3.3 set     [1,2]
            3.4重新组织一个选中的信息
            3.5根据商品的id查询商品的具体信息[SKU, SKU,SKu...]
            3.6需要将对象数据转换为字典数据

"""
from apps.users.models import Address
from apps.goods.models import SKU
from django.views import View
from django_redis import get_redis_connection
from utils.views import LoginRequiredJSONMixin


class OrderSettlementView(LoginRequiredJSONMixin, View):
    def get(self, request):
        # 1.获取用户信息
        user = request.user
        # 2.地址信息.
        #     2.1查询用户的地址信息[Address ,Address,...]
        try:
            addresses = Address.objects.filter(user=user, is_deleted=False)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '没有地址信息'})
        #     2.2将对象数据转换为字典數据
        address_list = []
        for address in addresses:
            address_list.append({
                'id': address.id,
                'province': address.province.name,
                'city': address.city.name,
                'district': address.district.name,
                'place': address.place,
                'receiver': address.receiver,
                'mobile': address.mobile
            })
        # 3.购物车中选中商品的信息
        #     3.1连接redis
        redis_cli = get_redis_connection('carts')
        pipeline = redis_cli.pipeline()
        #     3.2 hash    {sku_id: count, sku_id:count}
        pipeline.hgetall('carts_%s' % user.id)
        #     3.3 set     [1,2]
        pipeline.smembers('selected_%s' % user.id)
        # 我们接收管道统一执行之后，返回的结果
        result = pipeline.execute()
        # result = [hash结果,set结果]
        sku_ids_counts = result[0]
        selected_ids = result[1]
        #     3.4重新组织一个选中的信息
        selected_carts = {}
        for sku_id in selected_ids:
            selected_carts[int(sku_id)] = int(sku_ids_counts[sku_id])
        #     3.5根据商品的id查询商品的具体信息[SKU, SKU,SKu...]
        sku_list = []
        for sku_id, count in selected_carts.items():
            #     3.6需要将对象数据转换为字典数据
            sku = SKU.objects.get(id=sku_id)
            sku_list.append({
                'id': sku.id,
                'name': sku.name,
                'default_image_url': sku.default_image.url,
                'count': count,
                'price': sku.price
            })
        # 运费
        from decimal import Decimal
        freight = Decimal('10.00')
        context = {
            'skus': sku_list,
            'addresses': address_list,
            'freight': freight,
        }
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'context': context})


