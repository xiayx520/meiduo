import json
import re

from django.shortcuts import render



# Create your views here.
'''
需求分析:根据页面的功能(从上到下，从左到右)，哪些功能需要和后端配合完成
如何确定哪些功能需要和后端进行交互呢? ? ?
1.经验
2.关注类似网址的相似功能
'''
'''
判断用户名是否重复的功能。
前端:
        当用户输入用户名之后，失去焦点，发送一个axios(ajax)请求
后端(思路) :
请求:
        接收用户名
业务逻辑:
        根据用户名查询数据库，如果查询结果数量等于θ，说明没有注册
        如果查询结果数量等于1，说明有注册
响应
        JSON
        {code:0, count:0/1, errmsg:ok}
路由     
        GET         /usernames/<username>/count/
步骤:
1.接收用户名
2.根据用户名查询数据库
3.返回响应

'''
from django.views import View
from apps.users.models import User
from django.http import JsonResponse

class UsernameCountView(View):
    def get(self, request, username):
        # 1.接收用户名
        # if not re.match('[a-zA-Z0-9_-]{5,20}', username):
        #     return JsonResponse({'code': 200, 'errmsg': '用户名不满足要求'})

        # 2.根据用户名查询数据库
        count = User.objects.filter(username=username).count()
        # 3.返回响应
        return JsonResponse({'code': 0, 'count': count, 'errmsg': 'ok'})

class MobileCountView(View):
    """判断手机号是否重复注册"""

    def get(self, request, mobile):
        """
        :param request: 请求对象
        :param mobile: 手机号
        :return: JSON
        """
        count = User.objects.filter(mobile=mobile).count()
        return JsonResponse({'code': 0, 'count': count, 'errmsg': 'ok'})
'''
前端:
    当用户输入用户名，密码，确认密码，手机号，是否同意协议之后，会点击注册按钮
    前端会发送axios请求
后端:
    请求:     接收请求(JSON)。 获取数据
    业务逻辑:   验证数据。数据入库
    响应:     JSON{'code' :0,'errmsg':'ok'}
    0 成功   400失败
    路由:     POST     register/
    步骤:
        1.接收请求(POST------JSON)
        2.获取数据
        3.验证数据
            3.1用户名，密码，确认密码，手机号，是否同意协议
            3.2用户名不能重复
            3.3密码满足规则
            3.4确认密码和密码一致
            3.5手机号满足规则
            3.6需要同意协议
        4.数据入库
        5.返回响应
'''
class RegisterView(View):

    def post(self, request):
        # 1.接收请求(POST - -----JSON)
        body_bytes = request.body
        body_str = body_bytes.decode()
        body_dict = json.loads(body_str)
        # 2.获取数据
        username = body_dict.get('username')
        password = body_dict.get('password')
        password2 = body_dict.get('password2')
        mobile = body_dict.get('mobile')
        allow = body_dict.get('allow')
        # 接收短信验证码参数
        sms_code = body_dict.get('sms_code')
        # 3.验证数据
        #     3.1用户名，密码，确认密码，手机号，是否同意协议
        if not all([username, password, password2, mobile, allow]):
            return JsonResponse({'code': 400, 'errmsg': "参数不全"})
        #     3.2用户名不能重复
        if not re.match('[a-zA-Z0-9_-]{5,20}', username):
            return JsonResponse({'code': 400, 'errmsg': "用户名不满足规则"})
        #     3.3密码满足规则
        if not re.match('(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d]{8,}', password):
            return JsonResponse({'code': 400, 'errmsg': "密码需要大小写字母和数字组成"})
        #     3.4确认密码和密码一致
        if password2 != password:
            return JsonResponse({'code': 400, 'errmsg': "两次密码不一致"})
        #     3.5手机号满足规则
        if not re.match('(13[0-9]|14[01456879]|15[0-35-9]|16[2567]|17[0-8]|18[0-9]|19[0-35-9])\d{8}', mobile):
            return JsonResponse({'code': 400, 'errmsg': "手机号不满足规则"})
        #     3.6需要同意协议
        if allow != True:
            return JsonResponse({'code': 400, 'errmsg': "没有同意协议"})



        # 判断短信验证码是否正确：跟图形验证码的验证一样的逻辑
        # 提取服务端存储的短信验证码：以前怎么存储，现在就怎么提取
        from django_redis import get_redis_connection
        redis_cli = get_redis_connection('code')
        redis_sms_code = redis_cli.get('sms_%s' % mobile)  # sms_code_server是bytes
        # 判断短信验证码是否过期
        if redis_sms_code is None:
            return JsonResponse({'code': 400, 'errmsg': '短信验证码失效'})
        # 对比用户输入的和服务端存储的短信验证码是否一致
        if sms_code != redis_sms_code.decode():
            return JsonResponse({'code': 400, 'errmsg': '短信验证码有误'})



        # 4.数据入库
        # user = User(username=username, password=password, mobile=mobile)
        # user.save()
        #
        # User.objects.create(username=username, password=password, mobile=mobile)
        # 以上两种方式都是可以入库的，但是密码没有加密
        # 密码加密
        user = User.objects.create_user(username=username, password=password, mobile=mobile)

        # 如何设置session信息
        # request.session['user_id'] = user.id

        # 系统提供状态保持的方法
        from django.contrib.auth import login
        # request, user
        # 状态保持--登陆用户的状态的保持
        # user 已经登陆的用户的信息
        login(request, user)

        # 5.返回响应
        return JsonResponse({'code': 0, 'errmsg': "ok"})

# 状态保持  1.（注册自动登入） 2.注册跳转登入页面
# 两种方式1.Cookie
        # 2.Session





"""
前端：
        当用户把用户名和密码输入完成之后，会点击登录按钮。这个时候前端应该发送一个axios请求
后端:
        请求:           接收数据 ，验证数据
        业务逻辑:       验证用户名和密码是否正确 ，session
        响应:             返回JSON数据 θ成功。400 失败
           POST                    /login/
步骤:
    1.接收数据
    2.验证数据
    3.验证用户名和密码是否正确
    4.session
    5.判断是否记住登录
    6.返回响应
"""

class LoginView(View):

    def post(self, request):
        # 1.接收数据
        data = json.loads(request.body.decode())
        username = data.get('username')
        password = data.get('password')
        remembered = data.get('remembered')
        # 2.验证数据
        if not all([username, password]):
            return JsonResponse({'code': 400, 'errmsg': '参数不全'})

        # 确定 我们是根据手机号还是根据用户名进行查询
        # 修改User.USERNAME_FIELD 字段
        # authenticate就是根据USERNAME_FIELD来查询
        if re.match('(13[0-9]|14[01456879]|15[0-35-9]|16[2567]|17[0-8]|18[0-9]|19[0-35-9])\d{8}', username):
            User.USERNAME_FIELD = 'mobile'
        else:
            User.USERNAME_FIELD = 'username'

        # 3.验证用户名和密码是否正确
        # 通过模型根据用户名来查询
        # User.objects.get(username=username)
        # 方式2
        from django.contrib.auth import authenticate
        # authenticate 传递用户名和参数
        # 如果用户名和密码正确，返回User信息，否则放回空
        user = authenticate(username=username, password=password)
        if user is None:
            return JsonResponse({'code': 400, 'errmsg': '账号或密码错误'})
        # 4.session
        from django.contrib.auth import login
        login(request, user)
        # 5.判断是否记住登录
        if remembered:
            # 记住登陆   None代表2周过期
            request.session.set_expiry(None)

        else:
            # 不记住登陆  浏览器关闭 即过期
            request.session.set_expiry(0)
        # 6.返回响应
        response = JsonResponse({'code': 0, 'errmsg': '登入成功'})
        # 首页显示用户信息
        response.set_cookie('username', username)
        # 登录后合并购物车
        from apps.carts.utils import merge_cookie_to_redis
        response = merge_cookie_to_redis(request, response)
        return response

"""
前端    当用户点击退出按钮  前端发送一个axios delete请求
后端     请求
        业务逻辑        退出
        响应           返回json数据  
"""
from django.contrib.auth import logout


class LogoutView(View):
    def delete(self, request):
        logout(request)
        response = JsonResponse({'code': 0, 'errmsg': '成功退出'})
        response.delete_cookie('username')
        return response

# 用户中心,必须是登陆的用户
"""
LoginRequiredMixin 未登录的用户返回的 重定向  不是json数据
我们需要 json数据
"""
from utils.views import LoginRequiredJSONMixin


class CenterView(LoginRequiredJSONMixin, View):
    def get(self, request):
        # request.user 已经登录的用户信息
        # request.user 来源于中间件
        # 系统会进行判断 如果是登录用户，则可以获取到 登录用户对应的 模型实例数据
        # 如果不是登录用户，则request.user = AnonymousUser() 匿名用户
        info_data = {
            'username': request.user.username,
            'mobile': request.user.mobile,
            'email': request.user.email,
            'email_active': request.user.email_active,
        }
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'info_data': info_data})


"""
需求:         1.保存邮箱地址2.发送一封激活邮件 3. 用户激活邮件
前端:         当用户输入邮箱之后，点击保存●这个时候会发送axios请求●
后端:
        请求.         接收请求，获取数据
        业务逻辑       保存邮箱地址发送- -封澈活邮件
        响应          JSON code=0
        路由.             PUT
        步骤
            1.接收请求
            2.获取数据
            3.保存邮箱地址
            4.发送一封激活邮件
            5.返回响应
"""


class EmailView(LoginRequiredJSONMixin, View):

    def put(self, request):
        # 1.接收请求
        data = json.loads(request.body.decode())
        # 2.获取数据
        email = data.get('email')
        # 验证数据
        if not re.match('^[a-z0-9][\w\.\-]*@[a-z0-9\-]+(\.[a-z]{2,5}){1,2}$', email):
            return JsonResponse({'code': 400, 'errmsg': '邮件格式错误'})
        # 3.保存邮箱地址
        # request.user 就是 登录用户的实例对象
        user = request.user
        user.email = email
        user.save()
        # 4.发送一封激活邮件
            # 4.1设置邮件服务器 如 qq邮件
            # 4.2设置邮件的配置子信息，让django的哪个类来发送邮件
            # 4.3调用send_mail方法
        from django.core.mail import send_mail
        # subject, 主题
        subject = '美多商城邮箱验证'
        # message, 邮件内容,
        message = ''
        # 如果是html使用html_message
        # 对a标签的连接数据进行加密处理
        from apps.users.utils import generic_email_verify_token
        token = generic_email_verify_token(request.user.id)
        verify_url = 'http://www.meiduo.site:8080/success_verify_email.html?token=%s' % token
        html_message = '<p>尊敬的用户您好！</p>' \
                       '<p>感谢您使用美多商城。</p>' \
                       '<p>您的邮箱为：%s 。请点击此链接激活您的邮箱：</p>' \
                       '<p><a href="%s">%s<a></p>' % (email, verify_url, verify_url)
        # from_email, 发件人
        from_email = '美多商城<xiayuxuan521@vip.qq.com>'
        # recipient_list, 收件人列表
        recipient_list = [email, ]
        # send_mail(subject=subject,
        #           message=message,
        #           from_email=from_email,
        #           recipient_list=recipient_list,
        #           html_message=html_message)
        from celery_tasks.email.tasks import celery_send_email
        celery_send_email.delay(subject,
                                message,
                                from_email,
                                recipient_list,
                                html_message)
        # 5.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok'})


"""
需求(知道我们要干什么???) :           激活用户的邮件
前端(用户干了什么，传递了什么参数) :    用户会点击那个激活连接。那个激活连接携带了token
后端:
        请求:             接收请求，获取参数，验证参数
        业务逻辑:          user_ id,根据用户id查询数据，修改数据
        响应:             返回响应JSON
        路由:            PUT        emails/verification/说明 : token并 没有在body里
        步骤:
                        1.接收请求
                        2.获取参数
                        3.验证参数
                        4.获取user_ id
                        5.根据用户id查询数据
                        6.修改数据
                        7.返回响应JSON
"""


class EmailVerifyView(View):

    def put(self, request):
        # 1.接收请求
        params = request.GET
        # 2.获取参数
        token = params.get('token')
        # 3.验证参数
        if token is None:
            return JsonResponse({'code': 400, 'errmsg': '参数缺失'})
        # 4.获取user_id
        from apps.users.utils import check_emmail_vertify_token
        user_id = check_emmail_vertify_token(token)
        if user_id is None:
            return JsonResponse({'code': 400, 'errmsg': '参数缺失'})
        # 5.根据用户id查询数据
        user = User.objects.get(id=user_id)
        # 6.修改数据
        user.email_active = True
        user.save()
        # 7.返回响应JSON
        return JsonResponse({'code': 0, 'errmsg': '激活成功'})





"""
请求
业务逻辑（增删改查）
响应


增(注册)
    1.接收数据
    2.验证数据
    3.数据入库
    4.返回响应
删
    1.查询到指定记录
    2.删除数据(物理删除，逻辑删除)
    3.返回响应
改(个人的邮箱 )
    1.查询指定的记录.
    2.接收数据
    3.验证数据
    4.数据更新
    5.返回响应
查(个人 中心的数据展示，省市区)
    1.查询指定数据
    2.将对象数据转换为字典数据
    3.返回响应
 """


"""
需求:              新增地址
前端:             当用户填写完成地址信息后，前端应该发送一个axios请求，会携带相关信息(POST--body)
后端:
    请求:         接收请求，获取参数,验证参数
    业务逻辑:       数据入库
    响应:         返回响应
    路由:         POST            /addresses/create/
    步骤:
                    # 1.接收请求
                    # 2.获取参数，验证参数
                    # 3.数据入库.
                    # 4.返回响应
"""
from apps.users.models import Address


class AddressCreateView(LoginRequiredJSONMixin, View):

    def post(self, request):
        # 1.接收请求
        data = json.loads(request.body.decode())
        receiver = data.get('receiver')
        province_id = data.get('province_id')
        city_id = data.get('city_id')
        district_id = data.get('district_id')
        place = data.get('place')
        mobile = data.get('mobile')
        tel = data.get('tel')
        email = data.get('email')

        user = request.user
        # 2.获取参数，验证参数
        # 2.1 验证必传参数
        if not all([receiver, province_id, city_id, district_id, place, mobile]):
            return JsonResponse({'code': '400', 'errmsg': '缺少必传参数'})
        # 2.2 验证省市区的id是否正确
        # 2.3 详细地址的长度
        # 2.4 手机号
        if not re.match('(13[0-9]|14[01456879]|15[0-35-9]|16[2567]|17[0-8]|18[0-9]|19[0-35-9])\d{8}', mobile):
            return JsonResponse({'code': '400', 'errmsg': '参数mobile有误'})
        # 2.5 固定电话
        if tel:
            if not re.match('^(0[0-9]{2,3}-)?([2-9][0-9]{6,7})+(-[0-9]{1,4})?$', tel):
                return JsonResponse({'code': '400', 'errmsg': '参数tel有误'})
        # 2.6 邮箱
        if email:
            if not re.match('^[a-z0-9][\w\.\-]*@[a-z0-9\-]+(\.[a-z]{2,5}){1,2}$', email):
                return JsonResponse({'code': '400', 'errmsg': '参数email有误'})
        # 3.数据入库
        address = Address.objects.create(
            user=request.user,
            title=receiver,
            receiver=receiver,
            province_id=province_id,
            city_id=city_id,
            district_id=district_id,
            place=place,
            mobile=mobile,
            tel=tel,
            email=email,
        )
        # 新增地址成功，将新增的地址响应给前端实现局部刷新
        address_dict = {
            'id': address.id,
            'title': address.title,
            "receiver": address.receiver,
            "province": address.province.name,
            "city": address.city.name,
            "district": address.district.name,
            "place": address.place,
            "mobile": address.mobile,
            "tel": address.tel,
            "email": address.email
        }
        # 4.返回响应
        return JsonResponse({'code': '0', 'errmsg': 'ok', 'address': address_dict})


class AddressView(LoginRequiredJSONMixin, View):

    def get(self, request):
        # 1.查询指定数据

        user = request.user
        # addresses = user.addresses
        addresses = Address.objects.filter(user=user, is_deleted=False)
        # 2.将对象数据转换为字典数据
        addresses_list = []
        for address in addresses:
            addresses_list.append({
                "id": address.id,
                "title": address.title,
                "receiver": address.receiver,
                "province": address.province.name,
                "city": address.city.name,
                "district": address.district.name,
                "place": address.place,
                "mobile": address.mobile,
                "tel": address.tel,
                "email": address.email
            })
        # 3.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'addresses': addresses_list})



# 修改地址前后端逻辑
class UpdateDestroyAddressView(LoginRequiredJSONMixin, View):

    def put(self, request, address_id):
        # 1.查询指定的记录
        try:
            address = Address.objects.filter(id=address_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '没有该数据'})
        # 2.接收数据
        data = json.loads(request.body.decode())
        receiver = data.get('receiver')
        province_id = data.get('province_id')
        city_id = data.get('city_id')
        district_id = data.get('district_id')
        place = data.get('place')
        mobile = data.get('mobile')
        tel = data.get('tel')
        email = data.get('email')
        # 3.验证数据
        # 3.1 验证必传参数
        if not all([receiver, province_id, city_id, district_id, place, mobile]):
            return JsonResponse({'code': '400', 'errmsg': '缺少必传参数'})
        # 3.2 验证省市区的id是否正确
        # 3.3 详细地址的长度
        # 3.4 手机号
        if not re.match('(13[0-9]|14[01456879]|15[0-35-9]|16[2567]|17[0-8]|18[0-9]|19[0-35-9])\d{8}', mobile):
            return JsonResponse({'code': '400', 'errmsg': '参数mobile有误'})
        # 3.5 固定电话
        if tel:
            if not re.match('^(0[0-9]{2,3}-)?([2-9][0-9]{6,7})+(-[0-9]{1,4})?$', tel):
                return JsonResponse({'code': '400', 'errmsg': '参数tel有误'})
        # 3.6 邮箱
        if email:
            if not re.match('^[a-z0-9][\w\.\-]*@[a-z0-9\-]+(\.[a-z]{2,5}){1,2}$', email):
                return JsonResponse({'code': '400', 'errmsg': '参数email有误'})
        # 4.数据更新
        address.update(
            user=request.user,
            title=receiver,
            receiver=receiver,
            province_id=province_id,
            city_id=city_id,
            district_id=district_id,
            place=place,
            mobile=mobile,
            tel=tel,
            email=email
        )
        addresses = Address.objects.get(id=address_id)
        address_dict = {
            'id': addresses.id,
            'title': addresses.title,
            'receiver': addresses.receiver,
            "province": addresses.province.name,
            "city": addresses.city.name,
            "district": addresses.district.name,
            "place": addresses.place,
            "mobile": addresses.mobile,
            "tel": addresses.tel,
            "email": addresses.email
        }

        # 5.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'address': address_dict})

    def delete(self, request, address_id):
        # 1.查询到指定记录
        try:
            address = Address.objects.get(id=address_id)
            # 2.删除数据(物理删除，逻辑删除)
            address.is_deleted = True
            address.save()
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '删除地址失败'})

        # 3.返回响应
        return JsonResponse({'code': 0, 'errmsg': '删除地址成功'})


class DefaultAddressView(LoginRequiredJSONMixin, View):

    def put(self, request, address_id):
        # 1.查询指定的记录
        try:
            address = Address.objects.get(id=address_id)
            # 2.设置地址为默认地址
            request.user.default_address = address
            request.user.save()
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '设置默认地址失败'})

        # 5.返回响应
        return JsonResponse({'code': 0, 'errmsg': '设置默认地址成功'})


class UpdateTitleAddressView(LoginRequiredJSONMixin, View):
    def put(self, request, address_id):
        # 1.查询指定的记录
        try:
            address = Address.objects.get(id=address_id)
            # 2.接收数据
            data = json.loads(request.body.decode())
            title = data.get('title')
            # 3.数据更新
            address.title = title
            address.save()
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '修改地址标题失败'})

        # 4.返回响应
        return JsonResponse({'code': 0, 'errmsg': '修改地址标题成功'})


class ChangePasswordView(LoginRequiredJSONMixin, View):
    def put(self, request):

        # 2.接收数据
        data = json.loads(request.body.decode())
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        new_password2 = data.get('new_password2')
        # 3.验证数据
        if not all([old_password, new_password, new_password2]):
            return JsonResponse({'code': 400, 'errmsg': '缺少必传参数'})

        result = request.user.check_password(old_password)
        if not result:
            return JsonResponse({'code': 400, 'errmsg': '原始密码不正确'})

        if not re.match(r'^[0-9A-Za-z]{8,20}$', new_password):
            return JsonResponse({'code': 400, 'errmsg': '密码最少8位,最长20位'})

        if new_password != new_password2:
            return JsonResponse({'code': 400, 'errmsg': '两次输入密码不一致'})
        # 1.查询指定的记录
        try:
            # 4.数据更新
            request.user.set_password(new_password)
            request.user.save()
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '修改密码失败'})
        # 清理状态保持信息

        response = JsonResponse({'code': 0, 'errmsg': '修改密码成功'})
        response.delete_cookie('username')

        # 5.返回响应
        return response



"""
一.根据页面效果，分析需求(细心+经验)
    1.最近浏览记录只有登录用户才可以访问。我们只记录登录用户的浏览记录
    2.浏览记录应该有顺序
    3.没有分页
二,功能
    ①在用户访问商品详情的时候，添加浏览记录
    ②在个人中心，展示浏览记录
三，分析
    问题1:保存哪些数据? 
        用户id，商品id,顺序(访问时间)
    问题2:保存在哪里?-般要保存在数据库 (缺点: ①慢②频繁操作数据库)
        最好保存在redis中
    都可以。看公司具体的安排。服务器内存比较大。mysqL + redis
    key: value
    由于用户浏览记录跟用户浏览商品详情的顺序有关，所以我们选择使用Redis中的list类型存储
"""

"""
添加浏览记录
    前端:
        当登录用户，访问某一个具体SKU页面的时候，发送一个axios请求。请求携帝sku_ _id .
    后端:
        请求:         接收请求，获取请求参数，验证参数
        业务逻辑;       连接redis，先去重，在保存到redis中，只保存5条记录
        响应:         返回JSON
        路由:         POST        /browse_histories/
        步骤:
            1.接收请求
            2.获取请求参数
            3.验证参数
            4.连接redis   list
            5.去重
            6.保存到redis中
            7.只保存5条记录
            8.返回JSON
"""

"""
展示浏览记录
    前端:
            用户在访问浏览记录的时候，发送axios请求。请求会携带session信息
    后端:
        请求:
        业务逻辑;
            连接redis,获取redis数据([1,2,3]) . 根据商品id进行数据查询，将对象转换为字典
        响应:
            JSON
        路由:
            GET
    步骤:
        1.连接redis
        2.获取redis数据([1,2,3])
        3.根据商品id进行数据查询
        4.将对象转换为字典
        5.返回JSON
"""

from apps.goods.models import SKU
from django_redis import get_redis_connection


class UserBrowseHistoryView(LoginRequiredJSONMixin, View):
    """用户浏览记录"""
    def post(self, request):
        user = request.user
        # 1.接收请求
        data = json.loads(request.body.decode())
        # 2.获取请求参数
        sku_id = data.get('sku_id')
        # 3.验证参数
        try:
            sku = SKU.objects.get(id=sku_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '没有找到该物品'})
        # 4.连接redis     list
        redis_cli = get_redis_connection('history')
        # 5.去重(先删除，再添加)
        redis_cli.lrem('history_%s' % user.id, 0, sku_id)
        # 6.保存到redis中
        redis_cli.lpush('history_%s' % user.id, sku_id)
        # 7.只保存5条记录
        redis_cli.ltrim('history_%s' % user.id, 0, 4)
        # 8.返回JSON
        return JsonResponse({'code': 0, 'errmsg': 'ok'})

    def get(self, request):
        # 1.连接redis
        redis_cli = get_redis_connection('history')
        # 2.获取redis数据([1,2,3])
        user = request.user
        sku_ids = redis_cli.lrange('history_%s' % user.id, 0, -1)
        # 3.根据商品id进行数据查询
        skus_list = []
        for sku_id in sku_ids:
            sku = SKU.objects.get(id=sku_id)
            # 4.将对象转换为字典
            skus_list.append({
                'id': sku.id,
                'name': sku.name,
                'default_image_url': sku.default_image.url,
                'price': sku.price
            })
        # 5.返回JSON
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'skus': skus_list})
