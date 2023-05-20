from django.shortcuts import render

# Create your views here.
"""
第三方登录的步骤
    1.qq互联开放平台申请成为开发者
    2.qq互联创建应用
    3.按照文档操作
    3.1 准备工作
        # QQ登录参数
        # 我们申请的 客户端id
        QQ_CLIENT_ID = '101474184'
        # 我们申请的 客户端秘钥
        QQ_CLIENT_SECRET = 'c6ce949e04e12ecc909ae6a8b09b637c'
        # 我们申请时添加的: 登录成功后回调的路径
        QQ_REDIRECT_URI = 'http://www.meiduo.site:8080/oauth_callback.html'
    3.2 放置 qq登录的图标  （目的： 让我们点击图标跳转到第三方登录）
    3.3 根据oauth2.0 来获取code 和 token
            对于应用而言，需要进行两步：
            1.获取Authorization Code   表面是一个连接  实质上是要用户同意，然后获取token
            2.通过Authorization Code获取Access Token
    3.4 通过token获取openid
        openid是此网站上唯一对应用户身份的标识，网站可将此ID进行存储便于用户下次登录时辨识其身份，
        或将其与用户在网站上的原有账号进行绑定。
    把openid 和 用户信息进行一一对应的绑定
    流程：
    生成用户绑定链接---获取code---获取token---获取openid---保存openid
"""

"""
生咸用户绑定链接
前端:     当用户点击Q0登录围标的时候，前端应该发送一个axios(Ajax)请求
后端:
    请求
    业务逻辑            调用QQLoginTool生成跳转链接
    响应              返回跳转链接{"code":0,"qq_ login_ urt":"http://xx"}
    路由              GET          qq/authorization/
步骤
1.生成QQLoginTool 实例对象
2.调用对象的方法生成跳转链接
3.返回响应


404 路由部匹配
405 方法不内允许（没有实现对应的方法）
"""
from django.views import View
from QQLoginTool.QQtool import OAuthQQ
from django.http import JsonResponse
from meiduo_mall import settings


class QQLoginURLView(View):

    def get(self, request):
        # 1.生成QQLoginTool 实例对象
        # client_id=None,         appid
        # client_secret=None,     appsecret
        # redirect_uri=None,      用户同意登录后跳转的页面
        # state=None
        qq = OAuthQQ(client_id=settings.QQ_CLIENT_ID,
                     client_secret=settings.QQ_CLIENT_SECRET,
                     redirect_uri=settings.QQ_REDIRECT_URI,
                     state='xxxxx')
        # 2.调用对象的方法生成跳转链接
        qq_login_url = qq.get_qq_url()
        # 3.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'login_url': qq_login_url})

