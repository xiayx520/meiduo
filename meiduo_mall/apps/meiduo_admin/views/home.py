
"""
#基类
from rest_ framework.generics import GenericAPIView
#一般和Mixin配合使用        mixin(增删改查)
from rest_framework. generics import ListAPIView, RetrieveAPIView
#三级视图已经维承了Mixin http方法都不用写了

"""
from datetime import date
from apps.users.models import User
from rest_framework.response import Response
from rest_framework.views import APIView


class UserDailyActiveCountView(APIView):
    def get(self, request):
        # 获取当前日期
        today = date.today()
        # 获取活跃用户总数
        count = User.objects.filter(last_login__gte=today).count()
        return Response({'count': count, 'date': today})


class UserDailyOrderCountView(APIView):
    def get(self, request):
        # 获取当前日期
        today = date.today()
        # 获取当日下单用户数量  orders__create_time 订单创建时间
        count = User.objects.filter(orderinfo__create_time__gte=today).count()
        return Response({
            "count": count,
            "date": today
        })


class UserTotalCountView(APIView):
    def get(self, request):
        count = User.objects.all().count()
        today = date.today()
        return Response({
            "count": count,
            "date": today
        })


class UserDayIncrementView(APIView):
    def get(self, request):
        today = date.today()
        count = User.objects.filter(date_joined__gte=today).count()
        return Response({
            "count": count,
            "date": today
        })
