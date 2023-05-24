"""
生产者
消费者
celery -A celery_tasks.main worker -l INFO
-A指对应的应用程序, 其参数是项目中 Celery实例的位置。
worker指这里要启动的worker。
-l指日志等级，比如info等级。
队列（中间人，经纪人）
Celery  将这三个都实现了
"""
# 1. 为celery的运行设置django的环境
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'meiduo_mall.settings')
# 2. 创建celery实例
from celery import Celery
# 参数1：main 设置脚本路径  脚本路径是唯一的
app = Celery('celery_tasks')
# 3.设置broker
# 通过加载配置文件设置broker
app.config_from_object('celery_tasks.config')
# 4. 需要celery 自动检测指定包的任务
# autodiscover_tasks 参数是列表
# 列表中的元素是task的路径
app.autodiscover_tasks(['celery_tasks.sms', 'celery_tasks.email'])


