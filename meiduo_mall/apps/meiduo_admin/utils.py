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



