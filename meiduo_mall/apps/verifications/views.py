from django.shortcuts import render
from django.views import View
from django.http import HttpResponse, JsonResponse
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


'''
短信业务免费开发测试
1.注册
我们提供免费开发测试，【免费开发测试前，请先 注册 成为平台用户】。咨询在线客服


2.绑定测试号
免费开发测试需要在"控制台—管理—号码管理—测试号码"绑定 测试号码 。
3.开发测试
开发测试过程请参考 短信业务接口 及 Demo示例 / sdk参考（新版）示例。Java环境安装请参考"新版sdk"。


4.免费开发测试注意事项
    4.1.免费开发测试需要使用到"控制台首页"，开发者主账户相关信息，如主账号、应用ID等。
    
    4.2.免费开发测试使用的模板ID为1，具体内容：【云通讯】您的验证码是{1}，请于{2}分钟内正确输入。其中{1}和{2}为短信模板参数。
    
    4.3.测试成功后，即可申请短信模板并 正式使用 。


5.测试后正式使用注意事项
    5.1.将模板id参数改为您申请创建的模板id。
    
    5.2.将appid参数改为您创建模板归属应用的appid。
'''

'''
前端       当用户输入完手机号，图片验证码之后，前端发送一个axios请求
sms_codes/19869854559/?image_code=kjkh&image_code_id=5cafcab1-3e3d-47fa-86d9-17ba70c80e9d

后端       
    请求      接收请求，获取请求参数(路由有手机号，用户的困片验证码和UUID在查询字符串中)
    业务逻辑：  验证参数，验证围片验证码，生咸短信验证码 ，保存短信验证码，发送短信验证码
    响应        返回响应
                {'code':0, errmsg:'ok'}
                
    路由      GET   sms_codes/19869854559/?image_code=kjkh&image_code_id=5cafcab1-3e3d-47fa-86d9-17ba70c80e9d

    步骤         1.获取请求参数
                2.验证参数
                3.验证图片验证码
                4.生成短信验证码
                5.保存短信验证码
                6.发送短信验证码
                7.返回响应
'''


class SmsCodeView(View):
    """短信验证码"""
    def get(self, request, mobile):
        # 1.获取请求参数
        image_code = request.GET.get('image_code')
        uuid = request.GET.get('image_code_id')
        # 2.验证参数
        if not all([image_code, uuid]):
            return JsonResponse({'code': 400, 'errmsg': '参数不全'})
        # 3.验证图片验证码
        # 3.1连接redis
        from django_redis import get_redis_connection
        redis_cli = get_redis_connection('code')
        # 3.2获取redis数据
        redis_image_code = redis_cli.get('img_%s' % uuid)
        if redis_image_code is None:
            return JsonResponse({'code': 401, 'errmsg': '图片验证码已过期'})
        # 3.3对比
        if redis_image_code.decode().lower() != image_code.lower():
            return JsonResponse({'code': 401, 'errmsg': '图片验证码错误'})

        # 提取发送短信的标记
        send_flag = redis_cli.get("send_flag_%s" % mobile)
        if send_flag is not None:
            return JsonResponse({'code': 402, 'errmsg': '请不要重复发送短信验证码哦'})
        # 4.生成短信验证码
        from random import randint
        sms_code = '%04d' % randint(0, 9999)
        # 1.创建Redis管道
        pipeline = redis_cli.pipeline()
        # 2.将Redis请求添加到队列
        pipeline.setex('sms_%s' % mobile, 300, sms_code)
        pipeline.setex("send_flag_%s" % mobile, 90, 1)
        # 3.执行请求
        pipeline.execute()
        # # 5.保存短信验证码
        # redis_cli.setex('sms_%s' % mobile, 300, sms_code)
        # # 添加一个标记，有效期为90秒
        # redis_cli.setex("send_flag_%s" % mobile, 90, 1)
        # 6.发送短信验证码
        # from libs.yuntongxun.sms import CCP
        # CCP().send_template_sms(mobile, [sms_code, 5], 1)
        # celery 异步发送短信验证码
        from celery_tasks.sms.tasks import celery_send_sms_code
        # delay 的参数等同于 任务（函数）的参数
        celery_send_sms_code.delay(mobile, sms_code)
        # 7.返回响应
        return JsonResponse({'code': 0, 'errmsg': '发送短信成功'})



