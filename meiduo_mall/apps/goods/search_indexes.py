from haystack import indexes
from apps.goods.models import SKU

"""
θ.  我们需要在模型所对应的子应用中创建search_ _indexes.py 文件●以方便haystack来检索数据
1.  索引类必须维承自 indexes. SearchIndex， indexes . Indexable
2.  必须定义一个字段document=T rue
    字段名起什么都可以。text只是慣例 (大家习惯都这么做)。
    所有的索引的这个字段都一致就行
3.  use_ template=T rue
    允许我们来单独设置一个文件，来指定哪些字段进行检索
    这个单独的文件创建在哪里呢? ? ?
    模板文件夹下/search/indexes/子应用名目录/模型类名小写_text.txt
    
    
    数据             <----------Haystack--------->            elasticsearch
    运作:我们应该让haystack将数据获取到给es来生成索引
    在虚拟环境下          python manage.py rebuild_index

"""


class SKUIndex(indexes.SearchIndex, indexes.Indexable):
    """SKU索引数据模型类"""
    text = indexes.CharField(document=True, use_template=True)

    def get_model(self):
        """返回建立索引的模型类"""
        return SKU

    def index_queryset(self, using=None):
        """返回要建立索引的数据查询集"""
        return self.get_model().objects.filter(is_launched=True)
