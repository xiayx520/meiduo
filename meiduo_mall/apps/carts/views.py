import base64
import json
import pickle

from django.http import JsonResponse
from django.shortcuts import render

# Create your views here.
"""
    1. 京东的网址登录用户可以实现购物车，未登录用户可以实现购物车
        淘宝的网址必须是登录用户才可以实现购物车
    2. 登录用户数据保存在哪里?         服务器里        mysql/redis
                                    mysql
                                    redis       学习，购物车频繁增删改查
                                    mysql+redis
        未登录用户数据保存在哪里?      客户端          cookie
    3. 保存哪些数据?? ?
    redis:      user_id,sku_id(商品id),count(数量),selected (选中状态)
    cookie:     sku_id,count,selected,
    4. 数据的组织.
    redis:
            user_id,sku_id(商品id) , count(数量),selected (选中状态)
        user_id:
            sku_id:count
            xxx_sku_id:selected
 
            1:
                    1:10
                    xx_1: True
                    2:20
                    xx_2: False
                    3:30
                    xx_3: True
                    13个地方的空间
            
            
        迸一步优化! ! !
        为什么要优化呢? ? ?
        redis的数据保存在内存中我们应该尽量少的 占用redis的空间
            user_id:
                    sku_id:count
            selected
                user_ 1 :
                        id:数量
                        1: 10
                        2: 20
                        3: 30
                记录选中的商品
                1,3


                user_1:
                        1:10
                        2:20
                        3:30
                selected_1: {1,3}
                10个空间.
                
                user_1:
                    1:10
                    2:-20
                    3:30
                7个空间
                
    cookie:
            {
            sku_id: {count:xxx , selected:xxx},
            sku_id: {count:xxx, selected:xxx},
            sku_id: {count :xxx, selected:xxxx},
            }
    
    5.cookie字典转换为字符串保存起来，数据没有加密

        我们需要对购物车这类隐私数据进行密文存储。
        
        字典----》pickle ------二进制------》 Base64编码
        
        pickle模块是Python的标准模块，提供了对Python数据的序列化操作，可以将数据转换为bytes类型，且序列化速度快。
        pickle模块使用：
        pickle.dumps()将Python数据序列化为bytes类型数据。
        pickle.loads()将bytes类型数据反序列化为python数据。
        
        base64模块是Python的标准模块，可以对bytes类型数据进行编码，并得到bytes类型的密文数据。
        base64模块使用：
        base64.b64encode()将bytes类型数据进行base64编码，返回编码后的bytes类型数据。
        base64.b64deocde()将base64编码后的bytes类型数据进行解码，返回解码后的bytes类型数据。
"""
from django.views import View
from apps.goods.models import SKU
from django_redis import get_redis_connection


class CartsView(View):
    """
    前端:
        我们点击添加购物车之后，前端将商品id,数量 发送给后端
    后端:
        请求:     接收参数，验证参数
        业务逻辑:   根据商品id查询数据库看看商品id对不对
                    数据入库
                        登录用户
                                入redis
                                连接redis
                                获取用户id
                                hash
                                set
                                返回响应
                        未登录用户入cookie
                                先有cookie字典
                                字典转换为bytes
                                bytes类型数据base64编码
                                设置cookie
                                返回响应
        响应:     返回JSON

        路由:     post     carts/
        步骤:     1.接收数据
                2.验证数据
                3.判断用户的登录状态
                4.登录用户保存redis
                    4.1连接redis
                    4.2操作hash
                    4.3操作set
                    4.4返回响应
                5.未登录用户保存cookie
                    5.1先有cookie字典
                    5.2字典转换为bytes
                    5.3 bytes类型数据base64编码
                    5.4设置cookie
                    5.5返回响应

    """
    def post(self, request):
        # 1.接收数据 商品id,数量
        data = json.loads(request.body.decode())
        sku_id = data.get('sku_id')
        count = data.get('count')
        # 2.验证数据
        # 判断参数是否齐全
        if not all([sku_id, count]):
            return JsonResponse({'code': 400, 'errmsg': '缺少必传参数'})
        # 判断sku_id是否存在
        try:
            sku = SKU.objects.get(id=sku_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '查无此商品'})
        # 判断count是否为数字
        try:
            count = int(count)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '参数count有误'})
        # 3.判断用户的登录状态
        user = request.user
        if user.is_authenticated:
            # 4.登录用户保存redis
            #     4.1连接redis
            redis_cli = get_redis_connection('carts')
            pipeline = redis_cli.pipeline()
            #     4.2操作hash
            # 1.先获取之前的数据，然后累加
            # 2.hincrby累加操作
            # redis_cli.hset('carts_%s' % user.id, sku_id, count)
            pipeline.hincrby('carts_%s' % user.id, sku_id, count)
            #     4.3操作set
            # 默认选中
            pipeline.sadd('selected_%s' % user.id, sku_id)
            pipeline.execute()
            #     4.4返回响应
            return JsonResponse({'code': 0, 'errmsg': 'ok'})
        else:
            # 5.未登录用户保存cookie
            #     5.1先有cookie字典
            #     cookie:
            #             {
            #             sku_id: {count:xxx , selected:xxx},
            #             sku_id: {count:xxx, selected:xxx},
            #             sku_id: {count :xxx, selected:xxxx},
            #             }

            # 先读取cookie数据，
            cookie_carts = request.COOKIES.get('carts')
            # 判断商品有没有购物车数据
            if cookie_carts:
                # 对加密数据进行解密
                carts = pickle.loads(base64.b64decode(cookie_carts))
            else:
                carts = {}
            if sku_id in carts:
                # 购物车有商品id
                # {16 : {'count':3, 'selected': True}}
                origin_count = carts[sku_id]['count']
                count += origin_count
            # else:
                # 没有商品id
            carts[sku_id] = {
                'count': count,
                'selected': True
            }
            #     5.2字典转换为bytes
            carts_bytes = pickle.dumps(carts)
            #     5.3bytes类型数据base64编码
            base64encode = base64.b64encode(carts_bytes)
            #     5.4设置cookie
            response = JsonResponse({'code': 0, 'errmsg': 'ok'})
            # base64encode.decode()的作用是将bytes类型转换为str
            response.set_cookie('carts', base64encode.decode(), max_age=3600*24)
            #     5.5返回响应
            return response

    """
    1.判断用户是否登录
    2.登录用户查询redis
        2.1连接redis
        2.2 hash    {sku_id: count}
        2.3 set     {sku_id}
        2.4遍历判断
    3.未登录用户查询cookie
        3.1读取cookie数据
        3.2判断是否存在购物车数据
            如果存在，则解码        {sku_id: {count:Xxx,selected:xxx}}
            如果不存在，初始化空字典
    4.根据商品id查询商品信息
    5.将对象数据转换为字典数据
    6.返回响应I
    """
    def get(self, request):
        # 1.判断用户是否登录
        user = request.user
        if user.is_authenticated:
            # 2.登录用户查询redis
            # 2.1连接redis
            redis_cli = get_redis_connection('carts')
            # 2.2hash         {sku_id: count,sku_id: count,sku_id: count.....}
            sku_ids_counts = redis_cli.hgetall('carts_%s' % user.id)
            # 2.3set          {sku_id,sku_id,sku_id,sku_id....}
            selected_ids = redis_cli.smembers('selected_%s' % user.id)
            # 2.4将redis的数据转换为 和cookie一样
            # 这样就可以在 后续操作的时候统一操作    {sku_id: {count: Xxx, selected: xxx}}
            carts = {}
            for sku_id, count in sku_ids_counts.items():
                carts[int(sku_id)] = {
                    'count': int(count),
                    'selected': sku_id in selected_ids,
                }
        else:
            # 3.未登录用户查询cookie
            #     3.1读取cookie数据
            carts_cookie = request.COOKIES.get('carts')
            #     3.2判断是否存在购物车数据
            if carts_cookie is not None:
                # 如果存在，则解码        {sku_id: {count: Xxx, selected: xxx}}
                carts = pickle.loads(base64.b64decode(carts_cookie))
                # 如果不存在，初始化空字典
            else:
                carts = {}
        # 4.根据商品id查询商品信息
        # 可以直接過历carts
        # 也可以获取字典的最外层的key,最外层的所有key就是商品id
        sku_ids = carts.keys()
        # [1,2,3,4,5]
        # 可以遍历查询
        # 也可以用in
        # skus = SKU.objects.filter(id__in=sku_ids)
        sku_list = []
        for sku_id in sku_ids:
            sku = SKU.objects.get(id=sku_id)
            # 5.将对象数据转换为字典数据
            sku_list.append({
                'id': sku.id,
                'name': sku.name,
                'price': sku.price,
                'count': carts[sku.id]['count'],
                'selected': carts[sku.id]['selected'],
                'default_image_url': sku.default_image.url,
                'amount': carts[sku.id]['count']*sku.price,
            })
        # 6.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'cart_skus': sku_list})

    """
    1.获取用户信息
    2.接收数据
    3.验证数据
    4.登录用户更新redis
        4.1连接redis
        4.2 hash
        4.3 set
        4.4返回响应
    5.未登录用户更新cookie
        5.1先读取购物车数据
            判断有没有
            如果有则解密数据
            如果没有则初始化一个空字典
        5.2更新数据
        5.3重新最字典进行编码和base64加密
        5.4设置cookie
        5.5返回响应
    """

    def put(self, request):
        # 1.获取用户信息
        user = request.user
        # 2.接收数据
        data = json.loads(request.body.decode())
        sku_id = data.get('sku_id')
        selected = data.get('selected')
        count = data.get('count')
        # 3.验证数据
        # 验证数据是否完整
        if not all([sku_id, count]):
            return JsonResponse({'code': 400, 'errmsg': '参数缺失'})
        # 判断sku_id是否存在
        try:
            sku = SKU.objects.get(id=sku_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '查无此商品'})
        # 判断count是否为数字
        try:
            count = int(count)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '参数count有误'})
        if user.is_authenticated:
            # 4.登录用户更新redis
            #     4.1连接redis
            redis_cli = get_redis_connection('carts')
            #     4.2 hash
            redis_cli.hset('carts_%s' % user.id, sku_id, count)
            #     4.3 set
            if selected:
                redis_cli.sadd('selected_%s' % user.id, sku_id)
            else:
                redis_cli.srem('selected_%s' % user.id, sku_id)
            #     4.4返回响应
            return JsonResponse({'code': 0, 'errmsg': 'ok', 'cart_sku': {'count': count, 'selected': selected}})
        else:
            # 5.未登录用户更新cookie
            #     5.1先读取购物车数据
            cookie_carts = request.COOKIES.get('carts')
            #         判断有没有
            if cookie_carts is not None:
                #         如果有则解密数据
                carts = pickle.loads(base64.b64decode(cookie_carts))
            else:
                #         如果没有则初始化一个空字典
                carts = {}
            #     5.2更新数据
            if sku_id in carts:
                carts[sku_id] = {
                    'count': count,
                    'selected': selected,
                }
            #     5.3重新最字典进行编码和base64加密
            base64encode = base64.b64encode(pickle.dumps(carts))
            #     5.4设置cookie
            response = JsonResponse({'code': 0, 'errmsg': 'ok', 'cart_sku': {'count': count, 'selected': selected}})
            response.set_cookie('carts', base64encode.decode(), max_age=3600*24)
            #     5.5返回响应
            return response


    """
    1.接收请求
    2.验证参数
    3.根据用户状态
    4.登录用户操作redis
        4.1连接redis
        4.2 hash
        4.3 set
        4.4返回响应
    5.未登录用户操作cookie
        5.1读取cookie中的购物车数据
        判断数据是否存在
        存在则解码
        不存在则初始化字典
        5.2删除数据{}
        5.3我们需要对字典数据进行编码和base64的处理
        5.4设置cookie
        5.5返回响应
    """

    def delete(self, request):
        # 1.接收请求
        data = json.loads(request.body.decode())
        # 2.验证参数
        sku_id = data.get('sku_id')
        try:
            SKU.objects.get(id=sku_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '查无此商品'})
        # 3.根据用户状态
        user = request.user
        if user.is_authenticated:
            # 4.登录用户操作redis
            # 4.1连接redis
            redis_cli = get_redis_connection('carts')
            # 4.2hash
            redis_cli.hdel('carts_%s' % user.id, sku_id)
            # 4.3set
            redis_cli.srem('selected_%s' % user.id, sku_id)
            # 4.4返回响应
            return JsonResponse({'code': 0, 'errmsg': 'ok'})
        else:
            # 5.未登录用户操作cookie
            # 5.1读取cookie中的购物车数据
            cookie_carts = request.COOKIES.get('carts')
            #     判断数据是否存在
            if cookie_carts is not None:
                #     存在则解码
                carts = pickle.loads(base64.b64decode(cookie_carts))
                #     不存在则初始化字典
            else:
                carts = {}
            # 5.2删除数据{}
            del carts[sku_id]
            # 5.3我们需要对字典数据进行编码和base64的处理
            base64encode = base64.b64encode(pickle.dumps(carts))
            # 5.4设置cookie
            response = JsonResponse({'code': 0, 'errmsg': 'ok'})
            response.set_cookie('carts', base64encode.decode(), max_age=3600*24)
            # 5.5返回响应
            return response


class CartsSelectAllView(View):
    def put(self, request):
        # 接收参数
        data = json.loads(request.body.decode())
        selected = data.get('selected')
        # 验证参数
        if not isinstance(selected, bool):
            return JsonResponse({'code': 400, 'errmsg': '参数selected有误'})
        # 判断用户是否登录
        user = request.user
        if user.is_authenticated:
            # 登录操作redis
            redis_cli = get_redis_connection('carts')
            carts = redis_cli.hgetall('carts_%s' % user.id)
            sku_ids = carts.keys()
            if selected:
                # 如果选中
                redis_cli.sadd('selected_%s' % user.id, *sku_ids)
            else:
                # 没有选中
                redis_cli.srem('selected_%s' % user.id, *sku_ids)
            # 返回响应
            return JsonResponse({'code': 0, 'errmsg': 'ok'})
        else:
            # 未登录操作cookie
            cookie_carts = request.COOKIES.get('carts')
            if cookie_carts is not None:
                carts = pickle.loads(base64.b64decode(cookie_carts))
            else:
                carts = {}
            for sku_id in carts:
                carts[sku_id]['selected'] = selected
            base64encode = base64.b64encode(pickle.dumps(carts))
            response = JsonResponse({'code': 0, 'errmsg': 'ok'})
            response.set_cookie('carts', base64encode.decode(), max_age=3600*24)
            return response


class CartsSimpleView(View):
    def get(self, request):
        # 判断用户是否登录
        user = request.user
        if user.is_authenticated:
            # 登录用户操作redis
            redis_cli = get_redis_connection('carts')
            # {sku_id:count,sku_id:count,sku_id:count.......}
            sku_ids_counts = redis_cli.hgetall('carts_%s' % user.id)
            # {sku_id,sku_id,sku_id,sku_id....}
            selected_ids = redis_cli.smembers('selected_%s' % user.id)
            # 将redis中的两个数据统一格式，跟cookie中的格式一致，方便统一查询
            # {id:{count:xxx,selected:xxx}}
            carts = {}
            for sku_id, count in sku_ids_counts.items():
                carts[int(sku_id)] = {
                    'count': int(count),
                    'selected': sku_id in selected_ids
                }
        else:
            # 未登录用户操作cookie
            cookie_carts = request.COOKIES.get('carts')
            if cookie_carts:
                carts = pickle.loads(base64.b64decode(cookie_carts))
            else:
                carts = {}
        carts_list = []
        sku_ids = carts.keys()
        for sku_id in sku_ids:
            sku = SKU.objects.get(id=sku_id)
            carts_list.append({
                'id': sku.id,
                'name': sku.name,
                'count': carts[sku_id]['count'],
                'default_image_url': sku.default_image.url
            })
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'cart_skus': carts_list})




