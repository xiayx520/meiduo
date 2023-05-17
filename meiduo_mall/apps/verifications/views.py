from django.shortcuts import render
from django.views import View
from django.http import HttpResponse
# Create your views here.

'''
前端
    拼接一个url，然后给img，img发送请求
    url=http://ip:port/image_codes/uuid/

后端

    请求             接受路由中的uuid
    业务逻辑          生成图片验证码和图片二进制，通过redis把图片验证码保存起来
    响应              返回图片二进制

    路由           GET          image_codes/uuid/
    步骤          1.接受路由中的uuid
                2.生成图片验证码，和图片二进制
                3.通过redis把图片验证码保存起来
                4.返回图片二进制
'''


class ImageCodeView(View):

    def get(self, request, uuid):
        # 1.接受路由中的uuid
        # 2.生成图片验证码，和图片二进制
        from libs.captcha.captcha import captcha
        # text 是图片验证码的内容  如 kihs
        # image 是图片二进制
        text, image = captcha.generate_captcha()
        # 3.通过redis把图片验证码保存起来
        # 3.1 进行redis的连接
        from django_redis import get_redis_connection
        redis_cli = get_redis_connection('code')
        # 3.2指令操作
        # name time value
        redis_cli.setex('img_%s' % uuid, 100, text)
        # 4.返回图片二进制
        # 图片是二进制 不能返回json
        # content_type（MIME类型）=响应体的数据类型：大类/小类
        # 图片：image/jpeg image/git image/png
        return HttpResponse(image, content_type='image/jpeg')

