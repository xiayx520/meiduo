"""
    详情页面与首页不同
    详情页面的内容变化比较少●一般也就是修改商品的价格
    1.详情页面应该在上线的时候统一都生成一遍
    2.应该是运营人员修改的时候生成(定时任务)
"""
#!/usr/bin/env python
# ../当前目录的上一级，base_dir
import sys
sys.path.insert(0, '../')
# 告诉os djando 的配置文件在哪里
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "meiduo_mall.settings")
# 相当于当前目录有django
import django
django.setup()

from utils.goods import get_categories
from utils.goods import get_breadcrumb
from utils.goods import get_goods_specs
from apps.goods.models import SKU
from django.template import loader


def generic_static_sku_detail_html(sku):
    # 获取当前sku的信息
    # try:
    #     sku = SKU.objects.get(id=sku_id)
    # except Exception as e:
    #     return render(request, '404.html')
    # 1.分类数据
    categories = get_categories()
    # 2.面包屑
    breadcrumb = get_breadcrumb(sku.category)
    # 3.SKU信息
    # 4.规格信息
    goods_specs = get_goods_specs(sku)
    context = {
        'categories': categories,
        'breadcrumb': breadcrumb,
        'sku': sku,
        'specs': goods_specs,
    }
    # 加载模板
    detail_template = loader.get_template('detail.html')
    # 把数据给渲染模板
    template_text = detail_template.render(context)
    # 将首页html字符串写入到指定目录。命名为‘xxx.html’
    import os
    from meiduo_mall import settings
    file_path = os.path.join(os.path.dirname(settings.BASE_DIR), 'front_end_pc/goods/%s.html' % sku.id)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(template_text)
    print(sku.id)


skus = SKU.objects.all()
for sku in skus:
    generic_static_sku_detail_html(sku)

