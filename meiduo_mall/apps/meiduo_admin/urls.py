from django.urls import path
# from rest_framework_jwt.views import obtain_jwt_token
from apps.meiduo_admin.utils import meiduo_token
from apps.meiduo_admin.views import home, user

urlpatterns = [
    # path('authorizations/', obtain_jwt_token),
    path('authorizations/', meiduo_token),
    path('statistical/day_active/', home.UserDailyActiveCountView.as_view()),
    path('statistical/day_orders/', home.UserDailyOrderCountView.as_view()),

    # user
    path('users/', user.UserAPIView.as_view()),

]
