from django.urls import converters

class UsernameConverter:
    regex = '[a-zA-Z0-9_-]{5,20}'

    def to_python(self, value):
        return value


class MobileConverter:
    """自定义路由转换器去匹配手机号"""
    # 定义匹配手机号的正则表达式
    regex = '(13[0-9]|14[01456879]|15[0-35-9]|16[2567]|17[0-8]|18[0-9]|19[0-35-9])\d{8}'

    def to_python(self, value):
        # to_python：将匹配结果传递到视图内部时使用
        return value

class UUIDConverter:
    # 定义UUID的正则表达式
    regex = '[\w-]+'

    def to_python(self, value):
        # to_python：将匹配结果传递到视图内部时使用
        return value


class AreaIDConverter:

    regex = '[1-9]\d+'


    def to_python(self, value):

        return value







