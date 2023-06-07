from django.shortcuts import render

# Create your views here.

"""
关于模型的分析
1. 分局页面的效果，尽量多的分析字段
2. 去分析赛是保存在一个表中，还是多个表中（多举例说明）

分析表的关系的时候 最多不超过3个表
多对多（一般是三个表）

"""


# 上传图片的代码
# from fdfs_client.client import Fdfs_client
# # 1.创建客户端
# # 修改加载配置文件的路径
# client = Fdfs_client('utils/fastdfs/client.conf')
# # 2.上传图片
# client.upload_by_filename('/home/xiayuxuan/Desktop/image.jpg')
# 3.获取file_id  上传成功会返回字典数据，里面有file_id

from django.views import View
from utils.goods import get_categories
from apps.contents.models import ContentCategory


class IndexView(View):
    # 首页的数据有两类
    def get(self, request):
        # 1.商品分类的数据
        categories = get_categories()
        # 2.广告的数据
        contents = {}
        content_categories = ContentCategory.objects.all()
        for cat in content_categories:
            contents[cat.key] = cat.content_set.filter(status=True).order_by('sequence')
        # 渲染上下文
        # 把数据传递给模板
        context = {
            'categories': categories,
            'contents': contents,
        }
        # 模板使用的比较少
        return render(request, 'index.html', context)

