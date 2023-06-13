"""
需求:
        登录的时候，将Cooki数据合并到redis中
前端:
后端:
    请求:
        在登录的时候，获取cookie数据
    业务逻辑:
        合并到redis中
    响应:
抽象的问题具体化(举个例子)
1.读取cookie数据
2.初始化一个字典用于保存sku_ _id: count
初始化一个列表用于保存选中的商品id
初始化- -个列表用于保存未选中的商品id
3.遍历cookie数据
4.将字典数据，列表数据分别添加到redis中
5.删除cookie數据了

①当cookie数据和redis数据 有相同的商品id的时候，数量怎么办?? ?我们以cookie为主
②当cookie数据有，redis数据没有的，全部以cookie为主
③当redis中有的数据，cookie没有。不动


"""
import base64
import pickle

from django_redis import get_redis_connection


def merge_cookie_to_redis(request, response):
    # 1.读取cookie数据
    cookie_carts = request.COOKIES.get('carts')
    if cookie_carts is not None:
        carts = pickle.loads(base64.b64decode(cookie_carts))
    else:
        # cookie中没有数据就响应结果
        return response
    # 2.初始化一个字典用于保存sku_id: count
    cookie_dict = {}
    #   初始化一个列表用于保存选中的商品id
    selected_list = []
    #   初始化- -个列表用于保存未选中的商品id
    unselected_list = []
    # 3.遍历cookie数据
    for sku_id, selected_count_dict in carts.items():
        # 1: {count:666,selected:True}
        cookie_dict[sku_id] = selected_count_dict['count']
        if selected_count_dict['selected']:
            selected_list.append(sku_id)
        else:
            unselected_list.append(sku_id)

    # 4.将字典数据，列表数据分别添加到redis中
    user = request.user
    redis_cli = get_redis_connection('carts')
    pipeline = redis_cli.pipeline()
    # {sku_id:count,sku_id:count,....}
    pipeline.hmset('carts_%s' % user.id, cookie_dict)
    # selected_ id [1,3,2]
    if len(selected_list) > 0:
        # *selected_list 解包列表
        pipeline.sadd('selected_%s' % user.id, *selected_list)
    # unselected id [4,5,6]
    if len(unselected_list) > 0:
        pipeline.srem('selected_%s' % user.id, *unselected_list)
    pipeline.execute()
    # 5.删除cookie數据了
    response.delete_cookie('carts')
    return response
