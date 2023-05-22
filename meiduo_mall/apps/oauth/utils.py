# itsdangerous的基本使用
# 加密
from meiduo_mall import settings
# 1.导入itsdangerous
from itsdangerous import TimedJSONWebSignatureSerializer as Serializer
# TimedJSONWebSignatureSerializer 不仅可以加密，而且可以对数据设置一个时效


def generic_open(openid):
    # 2.创建类的实例对象
    # secret_key   密钥
    # expires_in=None  数据的过期时间(单位是s)
    s = Serializer(secret_key=settings.SECRET_KEY, expires_in=300)
    # 3.加密数据
    access_token = s.dumps({'openid': openid})
    # 将bytes类型的数据转换为str
    return access_token.decode()


def check_access_token(token):
    s = Serializer(secret_key=settings.SECRET_KEY, expires_in=300)
    try:
        result = s.loads(token)
    except Exception as e:
        return None
    else:
        return result.get('openid')
