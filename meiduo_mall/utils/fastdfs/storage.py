from django.core.files.storage import Storage
from django.conf import settings

# 1.自定义存储系统必须是 的子类：django.core.files.storage.Storage
# 2.必须能够在没有任何参数的情况下实例化你的存储系统。 这意味着任何设置都应从 ：django.conf.settings
# 3.存储类必须实现  _open() and _save() 方法以及适用于存储类的任何其他方法。
class MyStorage(Storage):
    """自定义文件存储系统，修改存储的方案"""

    def __init__(self, fdfs_base_url=None):
        """
        构造方法，可以不带参数，也可以携带参数
        :param base_url: Storage的IP
        """
        self.fdfs_base_url = fdfs_base_url or settings.FDFS_BASE_URL

    def _open(self, name, mode='rb'):
        """Retrieve the specified file from storage."""
        pass

    def _save(self, name, content, max_length=None):
        pass

    def url(self, name):

        # return "http://192.168.88.130:8888/" + name
        # return 'http://image.meiduo.site:8888/' + name
        return self.fdfs_base_url + name
