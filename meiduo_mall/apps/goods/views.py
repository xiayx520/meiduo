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



"""
前端:
            前端会发送一个axios请求，分类id 在路由中，
            分页的页码(第几页数据)，每页多少条数据，排序也会传递过来
后端:
        请求
                    接收参数
        业务逻辑
                    根据需求查询数据，将对象数据转换为字典数据
        响应
                    JSON
        路由
                    GET         /list/category_ id/skus/
        步骤
                1.接收参数
                2.获取分类id
                3.根据分类id进行分类数据的查询验证
                4.获取面色数据
                5.查询分类对应的sku数据，然后排序，然后分页
                6.返回响应
"""
from apps.goods.models import GoodsCategory
from django.http import JsonResponse
from utils.goods import get_breadcrumb
from apps.goods.models import SKU
from django.core.paginator import Paginator


class ListView(View):

    def get(self, request, category_id):
        # 1.接收参数
        # 排序字段
        ordering = request.GET.get('ordering')
        # 每页多少条数据
        page_size = request.GET.get('page_size')
        # 要第几页数据
        page = request.GET.get('page')
        # 2.获取分类id

        # 3.根据分类id进行分类数据的查询验证
        try:
            category = GoodsCategory.objects.get(id=category_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '获取mysql数据出错'})
        # 4.获取面包屑数据
        breadcrumb = get_breadcrumb(category)
        # 5.查询分类对应的sku数据，然后排序，然后分页
        skus = SKU.objects.filter(category=category, is_launched=True).order_by(ordering)
        # object_list, 列表数据
        # per_page    每页数据
        paginator = Paginator(skus, per_page=page_size)
        # 获取指定页码的数据
        try:
            page_skus = paginator.page(page)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': 'page数据出错'})
        # 获取总页数
        page_total = paginator.num_pages
        sku_list = []
        # 将对象转换为字典数据
        for sku in page_skus.object_list:
            sku_list.append({
                'id': sku.id,
                'default_image_url': sku.default_image.url,
                'name': sku.name,
                'price': sku.price,
            })

        # 6.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok',
                             'list': sku_list,
                             'breadcrumb': breadcrumb,
                             'count': page_total})



class HotGoodsView(View):

    def get(self, request, category_id):
        """提供商品热销排行JSON数据"""
        # 根据销量倒序
        skus = SKU.objects.filter(category_id=category_id, is_launched=True).order_by('-sales')[:2]
        sku_list = []
        for sku in skus:
            sku_list.append({
                'id': sku.id,
                'default_image_url': sku.default_image.url,
                'name': sku.name,
                'price': sku.price,
            })
        return JsonResponse({'code': 0, 'errmsg': 'ok', 'hot_skus': sku_list})


"""
    搜索
        1.我们不使用like
        2.我们使用全文检索,全文检索即在指定的任意字段中进行检索查询
        3.全文检索方案需要配合搜索引擎来实现
        4.搜索引擎,实现全文检索的搜索引擎，首选的是Elasticsearch。
            原理:关键词与词条的对应关系，并记录词条的位置
            Elasticsearch 不支持对中文进行分词建立索引，
            需要配合扩展elasticsearch-analysis-ik来实现中文分词处理。
"""

"""
    我们/数据           <--------- -Haystack--------->      elasticsearch
    我们是借助于haystack 来对接elasticsearch
    所以haystack可以帮助我们查询数据
"""
from haystack.views import SearchView
from django.http import JsonResponse


class SKUSearchView(SearchView):
    def create_response(self):
        context = self.get_context()
        # context里面的数据通过加断点来分析
        sku_list = []
        for sku in context['page'].object_list:
            sku_list.append({
                'id': sku.object.id,
                'name': sku.object.name,
                'price': sku.object.price,
                'default_image_url': sku.object.default_image.url,
                'searchkey': context.get('query'),
                'page_size': context['page'].paginator.num_pages,
                'count': context['page'].paginator.count
            })

        return JsonResponse(sku_list, safe=False)


"""
需求:
    详情页面
    1.分类数据
    2.面包屑
    3.SKU信息
    4.规格信息
    我们的详情页面也是需要静态化实现的
    但是我们再讲解静态化之前，应该可以先把详情页面的数据展示出来

"""
from utils.goods import get_goods_specs


class DetailView(View):
    def get(self, request, sku_id):
        # 获取当前sku的信息
        try:
            sku = SKU.objects.get(id=sku_id)
        except Exception as e:
            return render(request, '404.html')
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
        return render(request, 'detail.html', context)


"""
    需求:
            统计每一天的分类商品访问量
        前端:
            当访问具体页面的时候，会发送一个axios请求。携带分类id 
        后端:
            请求:
                接收请求，获取参数.
            业务逻辑:
                查询有没有，有的话更新数据，没有新建数据
            响应:
                返回JSON
            路由:
                POST        detail/visit/<category_id>/
            步骤:
                1.接收分类id
                2.验证参数(验证分类id)
                3.查询当天这个分类的记录有没有
                4.没有新建数据
                5.有的话更新数据
                6.返回响应
"""


from apps.goods.models import GoodsVisitCount
from datetime import date


class CategoryVisitCountView(View):

    def post(self, request, category_id):
        # 1.接收分类id
        # 2.验证参数(验证分类id)
        try:
            category = GoodsCategory.objects.get(id=category_id)
        except Exception as e:
            return JsonResponse({'code': 400, 'errmsg': '缺少必传参数'})
        # 3.查询当天这个分类的记录有没有
        try:
            today = date.today()
            gvc = GoodsVisitCount.objects.get(category=category, date=today)
        except Exception as e:
            # 4.没有新建数据
            GoodsVisitCount.objects.create(category=category,
                                           date=today,
                                           count=1)
        else:
            # 5.有的话更新数据
            gvc.count += 1
            gvc.save()
        # 6.返回响应
        return JsonResponse({'code': 0, 'errmsg': 'ok'})




