"""
首页，详情页面
我们都是先查询数据库的数据
然后再进行HTML页面的渲染.
不管是数据库的数据缓存,还是HTML页面的渲染(特别是分类渲染，比较慢)多少都会影响用户的体验
最好的体验是
用户直接就可以访问到 经过数据库查询，已经渲染的HTML页面静态化
"""
from apps.contents.models import ContentCategory
from utils.goods import get_categories
from django.template import loader
import time


def generate_static_index_html():
    """生成静态的主页html文件"""
    print("--------------%s-----------------" % time.ctime())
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
    # 加载渲染模板
    index_template = loader.get_template('index.html')
    # 把数据给渲染模板
    html_text = index_template.render(context)
    # 将首页html字符串写入到指定目录。命名为‘index.html’
    from meiduo_mall import settings
    import os
    file_path = os.path.join(os.path.dirname(settings.BASE_DIR), 'front_end_pc/index.html')
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html_text)

