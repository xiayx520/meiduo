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
from fdfs_client.client import Fdfs_client
# 1.创建客户端
# 修改加载配置文件的路径
client = Fdfs_client('utils/fastdfs/client.conf')
# 2.上传图片
client.upload_by_filename('/home/xiayuxuan/Desktop/image.jpg')
# 3.获取file_id  上传成功会返回字典数据，里面有file_id

