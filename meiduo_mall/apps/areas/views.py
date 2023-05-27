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
            2.返回响应

"""
from django.views import View
from apps.areas.models import Area
from django.http import JsonResponse


class AreaView(View):

    def get(self, request):
        provinces = Area.objects.filter(parent=None)
        # 将对象拆分为字典数据
        province_list = []
        for province in provinces:
            province_list.append({'id': province.id, 'name': province.name})

        return JsonResponse({'code': 0, 'errmsg': "ok", 'province_list': province_list})


