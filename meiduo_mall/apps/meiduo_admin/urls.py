from django.urls import path
# from rest_framework_jwt.views import obtain_jwt_token
from apps.meiduo_admin.utils import meiduo_token
from apps.meiduo_admin.views import home, user, images, sku, permissions

urlpatterns = [
    # path('authorizations/', obtain_jwt_token),
    path('authorizations/', meiduo_token),
    path('statistical/day_active/', home.UserDailyActiveCountView.as_view()),
    path('statistical/day_orders/', home.UserDailyOrderCountView.as_view()),
    path('statistical/total_count/', home.UserTotalCountView.as_view()),
    path('statistical/day_increment/', home.UserDayIncrementView.as_view()),

    # user
    path('users/', user.UserAPIView.as_view()),
    # images
    path('skus/simple/', images.SKUView.as_view()),
    # 三级分类
    path('skus/categories/', sku.SKUCategoriesView.as_view()),
    # SPU数据
    path('goods/simple/', sku.SPUListAPIView.as_view()),
    # SPU商品规格信息
    path('goods/<spu_id>/specs/', sku.SPUSpecAPIView.as_view()),
    # 权限中获取contenttype数据
    path('permission/content_types/', permissions.ContentTypeAPIView.as_view()),
    # 组中获取权限列表数据
    path('permission/simple/', permissions.GropPermissionListAPIView.as_view()),
    # 获取所有组
    path('permission/groups/simple/', permissions.AdminSimpleListAPIView.as_view()),
    # 品牌管理
    path('goods/brands/', sku.GoodsBrandsModelViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='brands-list'),
    path('goods/brands/<int:pk>/',
         sku.GoodsBrandsModelViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}),
         name='brands-detail'),
    # 频道管理
    path('goods/categories/', sku.GoodsCategoriesListAPIView.as_view()),
    path('goods/channel_types/', sku.GoodsChannelTypesListAPIView.as_view()),

    # 频道管理
    path('goods/channels/', sku.GoodsChannelsModelViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='channels-list'),
    path('goods/channels/<int:pk>/',
         sku.GoodsChannelsModelViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}),
         name='channels-detail'),
    # 订单数据
    path('orders/', sku.OrderInfoListAPIView.as_view()),
    # 订单详细数据
    path('orders/<order_id>/', sku.OrderInfoAPIView.as_view()),
    # 更新订单表状态数据
    path('orders/<order_id>/status/', sku.OrderUpdateView.as_view()),
    # 获取品牌信息
    path('goods/brands/simple/', sku.SPUBrandListView.as_view()),
    # 获取一级分类信息
    path('goods/channel/categories/', sku.SPUCategoryListView.as_view()),
    # 获取二级和三级分类
    path('goods/channel/categories/<category_id>/', sku.SPUCategoriesView.as_view()),
    # 规格表管理
    path('goods/specs/', sku.GoodsSpecsViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='specs-list'),
    path('goods/specs/<int:pk>/',
         sku.GoodsSpecsViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'}),
         name='specs-detail'),

    # 更新SKU表数据
    path('goods/<pk>/', sku.SPUUpdateView.as_view()),
    # 获取选项表管理的规格信息
    path('goods/specs/simple/', sku.SPUSpecListView.as_view()),
    # 更新规格选项表数据
    path('specs/options/<pk>/', sku.SPUOptionsUpdateView.as_view()),

]


from rest_framework.routers import DefaultRouter

# 创建路由实例
router = DefaultRouter()
# 注册路由
router.register('skus/images', images.ImageView, basename='image')

# ----------------------sku-----------------
router.register('skus', sku.SKUModelViewSet, basename='skus')

# ----------------------权限-----------------
router.register('permission/perms', permissions.PermissionModelView, basename='perms')

# ----------------------组-----------------
router.register('permission/groups', permissions.GropModelViewSet, basename='groups')

# ----------------------管理员管理-----------------
router.register('permission/admins', permissions.AdminUserModelViewSet, basename='admins')

# SPU表列表数据管理
router.register('goods', sku.SPUModelViewSet, basename='spus')

# SPU表列表数据管理
router.register('specs/options', sku.SPUOptionsModelViewSet, basename='options')

# 将生成的路由加到urlpatterns
urlpatterns += router.urls
