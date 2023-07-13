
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
