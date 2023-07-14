import apps.meiduo_admin.utils


def jwt_response_payload_handler(token, user=None, request=None):
    """
    自定义jwt认证成功返回数据
    token, 认证成功后，生成的token
    user=None, 认证成功后的用户
    request=None  请求
    """
    return {
        'token': token,
        'id': user.id,
        'username': user.username
    }


from rest_framework_jwt.serializers import JSONWebTokenSerializer
from django.contrib.auth import authenticate
from rest_framework import serializers
from django.utils.translation import ugettext as _
from rest_framework_jwt.settings import api_settings

jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER


class MeiduoTokenSerializer(JSONWebTokenSerializer):
    def validate(self, attrs):
        credentials = {
            self.username_field: attrs.get(self.username_field),
            'password': attrs.get('password')
        }

        if all(credentials.values()):
            user = authenticate(**credentials)

            if user:
                if not user.is_active:
                    msg = _('User account is disabled.')
                    raise serializers.ValidationError(msg)

                # 新增添加
                if not user.is_staff:
                    msg = _('User account is disabled.')
                    raise serializers.ValidationError(msg)

                payload = jwt_payload_handler(user)

                return {
                    'token': jwt_encode_handler(payload),
                    'user': user
                }
            else:
                msg = _('Unable to log in with provided credentials.')
                raise serializers.ValidationError(msg)
        else:
            msg = _('Must include "{username_field}" and "password".')
            msg = msg.format(username_field=self.username_field)
            raise serializers.ValidationError(msg)


from rest_framework_jwt.views import JSONWebTokenAPIView


class MeiduoObtainJSONWebToken(JSONWebTokenAPIView):
    """
    API View that receives a POST with a user's username and password.

    Returns a JSON Web Token that can be used for authenticated requests.
    """
    serializer_class = MeiduoTokenSerializer


meiduo_token = MeiduoObtainJSONWebToken.as_view()


from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from collections import OrderedDict


class PageNum(PageNumberPagination):
    # 1.开启分页
    # 2.设置默认每页多少条记录
    page_size = 5
    # 1.开启每页多少条记录可以通过传递的参数传递
    # 2. pagesize=xxx 每页多少条记录的key
    page_size_query_param = 'pagesize'
    # 最大一页多少条数据
    max_page_size = 20

    def get_paginated_response(self, data):
        return Response(OrderedDict([
            ('count', self.page.paginator.count),  # 总数量
            ('lists', data),  # 用户数据
            ('page', self.page.number),  # 当前页数
            ('pages', self.page.paginator.num_pages),  # 总页数
            ('pagesize', self.page.paginator.per_page),   # 一页多少数据
        ]))


