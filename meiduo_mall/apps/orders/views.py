import json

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


"""
需求:
            点击提交订单，生咸订单
前端:
            会发送axiso请求。POST携带数据 地址id,支付方式 携带用户 的session信息(cookie)
            没有必须要携带总金额， 商品id和数量(后端自己都可以获取到)
后端:
    请求:
            接收请求，验证数据
    业务逻辑:
            数据入库
    响应:
            返回响应
    
    路由:     POST
    步骤:
    1.接收请求          user, address_id, pay_method
    2.验证数据
    order_id主键(自己生成) 订单号不再采用数据库自增主键，而是由后端生成。
    支付状态由支付方式决定
    总数量，总金额，=  0
    运费
    3.数据入库 生成订单(订单基本信息表和订单商品信息表)
        3.1先保存订单基本信息
        3.2再保存订单商品信息
            连接redis
            获取hash
            获取set 
            最好重写组织一个数据，这个数据是选中的商品信息{sku_id:count,sku_id:count,sku_id:count}
            根据选中商品的id进行查询
            判断库存是否充足，
            如果充足，则库存减少，销量增加
            如果不充足，下单失败
            累加总数量和总金额
            保存订单商品信息
    4.更新订单的总数量和金额
    5.将redis中的商品信息移除
    6.返回响应  

"""
from apps.orders.models import OrderInfo, OrderGoods
from django.db import transaction


class OrderCommitView(LoginRequiredJSONMixin, View):
    def post(self, request):
        # 1.接收请求          user, address_id, pay_method
        user = request.user
        data = json.loads(request.body.decode())
        address_id = data.get('address_id')
        pay_method = data.get('pay_method')
        # 2.验证数据
        if not all([address_id, pay_method]):
            return JsonResponse({'code': 400, 'errmsg': '参数缺失'})
        # 判断address_id是否合法
        try:
            address = Address.objects.get(id=address_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '参数address_id错误'})
        # 判断pay_method是否合法
        if pay_method not in [OrderInfo.PAY_METHODS_ENUM['CASH'], OrderInfo.PAY_METHODS_ENUM['ALIPAY']]:
            return JsonResponse({'code': 400, 'errmsg': '参数pay_method错误'})
        # order_id主键(自己生成) 订单号不再采用数据库自增主键，而是由后端生成。
        # 生成订单编号：年月日时分秒微秒+用户编号
        from django.utils import timezone
        """
        timezone.localtime()
        这是一个 Django 提供的方法，用于将当前日期时间转换为与本地时区相关的日期时间对象。
        它返回的日期时间对象将包含本地时区信息。但是，它要求在使用之前，
        您已经通过设置 TIME_ZONE 选项来配置 Django 项目的时区设置。

        timezone.now()
        这是 Django 提供的一个方法，用于获取当前日期时间的带有时区信息的对象。
        它直接返回一个带有正确时区信息的日期时间对象，无需额外的配置或转换。
        """
        # order_id = timezone.localtime().strftime('%Y%m%d%H%M%S%f') + '%09d' % user.id
        order_id = timezone.now().strftime('%Y%m%d%H%M%S%f') + '%09d' % user.id
        # 支付状态由支付方式决定
        if pay_method == OrderInfo.PAY_METHODS_ENUM['CASH']:
            pay_status = OrderInfo.ORDER_STATUS_ENUM['UNSEND']
        else:
            pay_status = OrderInfo.ORDER_STATUS_ENUM['UNPAID']
        # 总数量，总金额，=  0
        from decimal import Decimal
        total_count = 0
        total_amount = Decimal('0')
        # 运费
        freight = Decimal('10.00')
        with transaction.atomic():
            # 创建保存点
            save_point = transaction.savepoint()
            # 3.数据入库 生成订单(订单基本信息表和订单商品信息表)
            #     3.1先保存订单基本信息
            orderinfo = OrderInfo.objects.create(
                order_id=order_id,
                user=user,
                address=address,
                total_count=total_count,
                total_amount=total_amount,
                freight=freight,
                pay_method=pay_method,
                status=pay_status
            )
            #     3.2再保存订单商品信息
            #         连接redis
            redis_cli = get_redis_connection('carts')
            #         获取hash
            sku_ids_counts = redis_cli.hgetall('carts_%s' % user.id)
            #         获取set
            selected_ids = redis_cli.smembers('selected_%s' % user.id)
            #         最好重写组织一个数据，这个数据是选中的商品信息
            #         {sku_id:count,sku_id:count,sku_id:count}
            carts = {}
            for sku_id in selected_ids:
                carts[int(sku_id)] = int(sku_ids_counts[sku_id])
            #         根据选中商品的id进行查询
            for sku_id, count in carts.items():
                while True:
                    sku = SKU.objects.get(id=sku_id)
                    #         判断库存是否充足，
                    if sku.stock < count:
                        #         如果不充足，下单失败
                        # 回滚到保存点
                        transaction.savepoint_rollback(save_point)
                        return JsonResponse({'code': 400, 'errmsg': '库存不足'})
                    # 模拟延迟
                    from time import sleep
                    # sleep(5)
                    #         如果充足，则库存减少，销量增加
                    # sku.stock -= count
                    # sku.sales += count
                    # sku.save()
                    # 1.先记录一个数据，哪个都可以，我们记录库存
                    old_stock = sku.stock
                    # 2.我们更新的时候，对比一下记录对不对
                    new_stock = sku.stock - count
                    new_sales = sku.sales + count

                    result = SKU.objects.filter(id=sku_id, stock=old_stock).update(stock=new_stock, sales=new_sales)
                    # result = 1 表示有一条记录修改成功
                    # result = 0 表示没有更新
                    if result == 0:
                        sleep(0.005)
                        continue
                        # transaction.savepoint_rollback(save_point)
                        # return JsonResponse({'code': 400, 'errmsg': '下单失败--------'})
                    #         累加总数量和总金额
                    orderinfo.total_count += count
                    orderinfo.total_amount += count*sku.price
                    #         保存订单商品信息
                    OrderGoods.objects.create(
                        order=orderinfo,
                        sku=sku,
                        count=count,
                        price=sku.price
                    )
                    break
            # 添加邮费和保存订单信息
            orderinfo.total_amount += orderinfo.freight
            # 4.更新订单的总数量和金额
            orderinfo.save()
            # 提交从保存点到当前状态的所有数据库事务操作
            transaction.savepoint_commit(save_point)
        # 5.将redis中的商品信息移除
        pl = redis_cli.pipeline()
        pl.hdel('carts_%s' % user.id, *selected_ids)
        pl.srem('selected_%s' % user.id, *selected_ids)
        pl.execute()
        # 6.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'order_id': order_id})


"""
解决并发的超卖问题:
①队列
②锁
    悲观锁:
        当查询某条记录时 ，即让数据库为该记录加锁，锁住记录后别人无法操作
        悲观锁类攸于我们在多线程资源竞争时添加的互斥锁，容易出现死锁现象
    
    
    乐观锁:
        乐观锁并不是具的锁。
        在更新的时候判断此时的库存是否是之前查询出的库存，
        如果相同，表示没人修改，可以更新库存，否则表示别人抢过资源，不再执行库存更新。
        
        
     采用乐观锁:   
        步骤:
        1.先记录某一个数据
        2.我更新的时候，再比对一.下这个记录对不对

MySQL数据库事务隔离级别主要有四种：

    Serializable：串行化，一个事务一个事务的执行。
    Repeatable read：可重复读，无论其他事务是否修改并提交了数据，在这个事务中看到的数据值始终不受其他事务影响。
    Read committed：读取已提交，其他事务提交了对数据的修改后，本事务就能读取到修改后的数据值。
    Read uncommitted：读取未提交，其他事务只要修改了数据，即使未提交，本事务也能看到修改后的数据值。
MySQL数据库默认使用可重复读（ Repeatable read）。
使用乐观锁的时候，如果一个事务修改了库存并提交了事务，那其他的事务应该可以读取到修改后的数据值，
所以不能使用可重复读的隔离级别，应该修改为读取已提交（Read committed）。
"""

