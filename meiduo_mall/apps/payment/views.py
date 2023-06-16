
from django.shortcuts import render

# Create your views here.
"""
1.到相应的开放平台注册成为开发者
2.创建应用.
3.按照文档开发
    我们不需要创建应用(测试学习)cat 
    支付宝为我们测试提供了沙箱(测试)环境
    设置公钥和私钥
    
    美多商城一对(我们弄)
    支付宝一对(它自己弄)

    
    在整个支付流程中,我们(美多商城)需要做的就是2件事
        ①生成跳转到支付宝的链接
        ②保存交易完成后,支付宝返回的交易流水号
        
        
        
        
        
需求：    
            当用户点击去支付按钮的时候,要后端生成一个跳转的连接
前端:
            axios请求。携帝订单id
后端:
        请求      获取订单id
        业务逻辑: 生成支付宝链接(读取文档)
                读取应用私钥和支付宝公钥
                创建支付宝实例,调用支付宝的方法
                拼接连接
        响应:
路由:     GET     payment/order_id/
    步骤:
            1.获取订单id
            2.验证订单id (根据订单id查询订单信息)
            3.读取应用私钥和支付宝公钥
            4.创建支付宝实例
            5.调用支付宝的支付方法
            6.拼接连接
            7.返回响应


买家账号dvklac6052@sandbox.com
登录密码111111
支付密码111111
"""
from django.views import View
from apps.orders.views import OrderInfo
from utils.views import LoginRequiredJSONMixin
from django.http import JsonResponse
from meiduo_mall import settings
from alipay import AliPayConfig
from alipay import AliPay


class PayUrlView(LoginRequiredJSONMixin, View):
    def get(self, request, order_id):
        # 1.获取订单id
        user = request.user
        # 2.验证订单id (根据订单id查询订单信息)
        try:
            order = OrderInfo.objects.get(user=user,
                                          order_id=order_id,
                                          status=OrderInfo.ORDER_STATUS_ENUM['UNPAID'])
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '订单信息错误'})
        # 3.读取应用私钥和支付宝公钥
        app_private_key_string = open(settings.APP_PRIVATE_KEY_PATH).read()
        alipay_public_key_string = open(settings.ALIPAY_PUBLIC_KEY_PATH).read()
        # 4.创建支付宝实例
        alipay = AliPay(
            appid=settings.ALIPAY_APPID,
            app_notify_url=None,  # 默认回调 url
            app_private_key_string=app_private_key_string,
            # 支付宝的公钥，验证支付宝回传消息使用，不是你自己的公钥,
            alipay_public_key_string=alipay_public_key_string,
            sign_type="RSA2",  # RSA 或者 RSA2
            debug=settings.ALIPAY_DEBUG,  # 默认 False
            verbose=False,  # 输出调试数据
            config=AliPayConfig(timeout=15)  # 可选，请求超时时间
        )
        # 5.调用支付宝的支付方法
        subject = "美多商城测试订单"
        # 电脑网站支付，需要跳转到：https://openapi.alipay.com/gateway.do? + order_string
        order_string = alipay.api_alipay_trade_page_pay(
            out_trade_no=order_id,
            total_amount=str(order.total_amount),
            subject=subject,
            return_url=settings.ALIPAY_RETURN_URL,
            notify_url="https://example.com/notify"  # 可选，不填则使用默认 notify url
        )
        # 6.拼接连接
        # 真实环境电脑网站支付网关：https://openapi.alipay.com/gateway.do? + order_string
        # 沙箱环境电脑网站支付网关：https://openapi.alipaydev.com/gateway.do? + order_string
        alipay_url = settings.ALIPAY_URL + "?" + order_string
        # 7.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'alipay_url': alipay_url})


"""
前端:
        当用户支付完成之后,会跳转到指定商品页面
        页面中的请求查询字符串中有支付相关信息
        前端把这些数据提交给后端就可以了
后端:
        请求:         接收数据
        业务逻辑:    查询字符串转换为字典,验证数据,验证没有问题获取支付宝交易流水号
                    改变订单状态
        响应:
        路由:         PUT     payment/ status/
        
        步骤:
            1.接收数据
            2.查询字符串转换为字典验证数据
            3.验证没有问题获取支付宝交易流水号
            4.改变订单状态
            5.返回响应


"""
from apps.payment.models import Payment


class PaymentStatusView(View):
    def put(self, request):
        # 1.接收数据
        data = request.GET
        # 2.查询字符串转换为字典验证数据
        data_dict = data.dict()
        signature = data_dict.pop("sign")
        # 3.读取应用私钥和支付宝公钥
        app_private_key_string = open(settings.APP_PRIVATE_KEY_PATH).read()
        alipay_public_key_string = open(settings.ALIPAY_PUBLIC_KEY_PATH).read()
        # 4.创建支付宝实例
        alipay = AliPay(
            appid=settings.ALIPAY_APPID,
            app_notify_url=None,  # 默认回调 url
            app_private_key_string=app_private_key_string,
            # 支付宝的公钥，验证支付宝回传消息使用，不是你自己的公钥,
            alipay_public_key_string=alipay_public_key_string,
            sign_type="RSA2",  # RSA 或者 RSA2
            debug=settings.ALIPAY_DEBUG,  # 默认 False
            verbose=False,  # 输出调试数据
            config=AliPayConfig(timeout=15)  # 可选，请求超时时间
        )
        # 3.验证没有问题获取支付宝交易流水号
        success = alipay.verify(data_dict, signature)
        if success:
            # 获取trade_no String 必填64  支付宝交易号
            # out_trade_no  商户订单号
            trade_no = data.get('trade_no')
            order_id = data.get('out_trade_no')
            # 保存支付宝交易号和商品id
            Payment.objects.create(
                trade_id=trade_no,
                order_id=order_id
            )
            # 4.改变订单状态
            OrderInfo.objects.filter(order_id=order_id).update(status=OrderInfo.ORDER_STATUS_ENUM['UNSEND'])
            return JsonResponse({'code': 0, 'errmsg': 'ok', 'trade_id': trade_no})
        else:
            # 5.返回响应
            return JsonResponse({'code': 400, 'errmsg': '请到个人中心的订单中查询订单状态'})

