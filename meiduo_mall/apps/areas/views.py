from django.shortcuts import render

# Create your views here.
"""
需求
    获取省份信息
前端
    当页面加载的时候，会发送axios请求，来获取省份信息
后端
    请求             不需要请求参数
    业务逻辑          查询省份信息
    响应              json
    
    路由              areas/
    步骤      
            1.查询省份信息
            2.将对象转换为字典数据
            3.返回响应

"""
from django.views import View
from apps.areas.models import Area
from django.http import JsonResponse
from django.core.cache import cache


class AreaView(View):

    def get(self, request):
        province_list = cache.get('province_list')
        if province_list is None:
            # 1.查询省份信息
            provinces = Area.objects.filter(parent=None)
            # 2.将对象转换为字典数据
            province_list = []
            for province in provinces:
                province_list.append({'id': province.id, 'name': province.name})
            cache.set('province_list', province_list, 24*3600)

        return JsonResponse({'code': 0, 'errmsg': "ok", 'province_list': province_list})


"""
需求
    获取市区县信息
前端
    当页面加载的时候，会发送axios请求，来获取市区县信息
后端
    请求            省份id，市区县id
    业务逻辑          根据id查询市区县信息
    响应              json

    路由              areas/id/
    步骤      
            1.查询市区县信息
            2.将对象转换为字典数据
            3.返回响应

"""


class SubAreaView(View):

    def get(self, request, id):

        data_list = cache.get('city:%s' % id)
        if data_list is None:

            # 1.查询市区县信息
            up_level = Area.objects.get(id=id)
            down_level = up_level.subs.all()
            # 2.将对象转换为字典数据
            data_list = []
            for item in down_level:
                data_list.append({'id': item.id, 'name': item.name})
            cache.set('city:%s' % id, data_list, 24*3600)

        # 3.返回响应
        return JsonResponse({'code': 0, 'errmsg': "ok", 'sub_data': {'subs': data_list}})
