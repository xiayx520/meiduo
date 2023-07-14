"""
用户管理
    用户展示    获取用户信息，实现分页和搜索功能
                1.先实现用户查询
                    1.1 查询所有用户
                    1.2将对象列表转换为满足需求的字典列表(序列化器)
                    1.3返回响应
                2.再实现搜索功能
                3.最后实现分页
    新增用户    增加一个测试用户

"""
from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, ListCreateAPIView
from apps.users.models import User
from apps.meiduo_admin.serializers.user import UserModelSerializer
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from collections import OrderedDict
from apps.meiduo_admin.utils import PageNum


# class PageNum(PageNumberPagination):
#     # 1.开启分页
#     # 2.设置默认每页多少条记录
#     page_size = 5
#     # 1.开启每页多少条记录可以通过传递的参数传递
#     # 2. pagesize=xxx 每页多少条记录的key
#     page_size_query_param = 'pagesize'
#     # 最大一页多少条数据
#     max_page_size = 20
#
#     def get_paginated_response(self, data):
#         return Response(OrderedDict([
#             ('count', self.page.paginator.count),  # 总数量
#             ('lists', data),  # 用户数据
#             ('page', self.page.number),  # 当前页数
#             ('pages', self.page.paginator.num_pages),  # 总页数
#             ('pagesize', self.page.paginator.per_page),   # 一页多少数据
#         ]))
#

class UserAPIView(ListCreateAPIView):
    # queryset = User.objects.all()
    # 设置属性queryset 只能设置一个查询结果集
    # 设置方法def get queryset(self): 可以根据 不同的业务逻辑返回不同的查询结果集
    def get_queryset(self):
        keyword = self.request.query_params.get('keyword')
        if keyword is '' or keyword is None:
            return User.objects.all()
        else:
            return User.objects.filter(username__contains=keyword)
    serializer_class = UserModelSerializer
    pagination_class = PageNum

