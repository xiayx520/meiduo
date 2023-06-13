import json
import re

from django.shortcuts import render

from apps.oauth.utils import generic_open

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


"""

需求:         获取code, 通过code换取token，再通过token换取openid
前端:
                应该获取用户同意登录的code。把这个code发送给后端
后端:
        请求.         获取code
        业务逻辑      通过code换取token，再通过token换取openid
                    根据openid进行判断
                    如果没有绑定过，则需要绑定
                    如果绑定过，则直接登录
        响应.
        路由          GET         oauth_callback/?code =Xxxxx
    步骤
                1.获取Code
                2.通过code换取token
                3.再通过token换取openid
                4.根据openid进行判断
                5.如果没有绑定过，则需要绑定
                6.如果绑定过，则直接登录

"""
from apps.oauth.models import OAuthQQUser
from django.contrib.auth import login
from django_redis import get_redis_connection
from apps.users.models import User


class OauthQQView(View):

    def get(self, request):
        # 1.获取Code
        code = request.GET.get('code')
        if code is None:
            return JsonResponse({'code': 0, 'errmsg': '缺少code'})
        # 2.通过code换取token
        qq = OAuthQQ(client_id=settings.QQ_CLIENT_ID,
                     client_secret=settings.QQ_CLIENT_SECRET,
                     redirect_uri=settings.QQ_REDIRECT_URI,
                     state='xxxxx')
        # 'C9B3ECE0409B51BF6B1904AD965586C1'
        token = qq.get_access_token(code)
        # 3.再通过token换取openid
        # 'AA84F0FAA787B2BE7E57CE27ADD6498D'
        openid = qq.get_open_id(token)
        # 4.根据openid进行判断
        try:
            qquser = OAuthQQUser.objects.get(openid=openid)
        except Exception as e:
            # 不存在
            # 5.如果没有绑定过，则需要绑定

            access_token = generic_open(openid)
            response = JsonResponse({'code': 400, 'access_token': access_token})
            return response
        else:
            # 6.如果绑定过，则直接登录
            # 6.1 设置session
            login(request, qquser.user)
            # 6.2 设置cookie
            response = JsonResponse({'code': 0, 'errmsg': 'ok'})
            response.set_cookie('username', qquser.user.username)
            # 登录后合并购物车
            from apps.carts.utils import merge_cookie_to_redis
            response = merge_cookie_to_redis(request, response)
            return response

    def post(self, request):
        """美多商城用户绑定到openid"""
        # 1.接收请求
        data = json.loads(request.body.decode())
        # 2.获取请求参数openid
        mobile = data.get('mobile')
        password = data.get('password')
        sms_code = data.get('sms_code')
        access_token = data.get('access_token')
        # 验证
        if not all([mobile, password, sms_code]):
            return JsonResponse({'code': 400, 'errmsg': '参数不全'})
        if not re.match('(13[0-9]|14[01456879]|15[0-35-9]|16[2567]|17[0-8]|18[0-9]|19[0-35-9])\d{8}', mobile):
            return JsonResponse({'code': 400, 'errmsg': '请输入正确的手机号码'})
        if not re.match('(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d]{8,}', password):
            return JsonResponse({'code': 400, 'errmsg': '请输入8-20位的密码'})
        # 创建 redis 链接对象:
        redis_cli = get_redis_connection('code')
        # 从 redis 中获取 sms_code 值:
        redis_sms_code = redis_cli.get('sms_%s' % mobile)
        if redis_sms_code is None:
            return JsonResponse({'code': 400, 'errmsg': '短信验证码过期'})
        # 对比用户输入的和服务端存储的短信验证码是否一致
        if sms_code != redis_sms_code.decode():
            return JsonResponse({'code': 400, 'errmsg': '短信验证码有误'})

        # 添加对access-token的解密
        from apps.oauth.utils import check_access_token
        openid = check_access_token(access_token)
        if openid is None:
            return JsonResponse({'code': 400, 'errmsg': '参数缺失'})
        # 3.根据手机号进行用户信息的查询
        try:
            user = User.objects.get(mobile=mobile)
        except Exception as e:
            # 手机号不存在
            # 5.查询到用户手机号没有注册。我们就创建一个user信息。然后再绑定
            user = User.objects.create_user(username=mobile, mobile=mobile, password=password)
        else:
            # 手机号存在
            # 4.查询到用户手机号已经注册了 判断密码是否正确。密码正确就可以直接保存(绑定)用户 和openid信息
            if not user.check_password(password):
                return JsonResponse({'code': 400, 'errmsg': '账号或者密码错误'})
        OAuthQQUser.objects.create(user=user, openid=openid)
        # 6.完成状态保持
        login(request, user)
        response = JsonResponse({'code': 0, 'errmsg': 'ok'})
        response.set_cookie('username', user.username)
        # 7.返回响应
        return response

"""
需求：     绑定账号信息
        QQ(openid)和美多的账号信息
前端: 当用户输入手机号，密码，短信验证码之后就发送axios请求。请求需要携带mobile, password, sms_ code, access_ token(openid)
后端:
    请求:         接收请求，获取请求参数
    业务逻辑:       绑定， 完成状态保持
    响应:         返回code=θ跳转到首页
    路由:         POST oauth_callback/
步骤:
        1.接收请求
        2.获取请求参数openid
        3.根据手机号进行用户信息的查询
        4.查询到用户手机号已经注册了 判断密码是否正确。密码正确就可以直接保存(绑定)用户 和openid信息
        5.查询到用户手机号没有注册。我们就创建一个user信息。然后再绑定
        6.完成状态保持
        7.返回响应

"""









