from django.urls import path
from apps.users.views import UsernameCountView, RegisterView, MobileCountView
from apps.users.views import LoginView, LogoutView, CenterView, EmailView, EmailVerifyView, AddressCreateView
from apps.users.views import AddressView, UpdateDestroyAddressView, DefaultAddressView, UpdateTitleAddressView
from apps.users.views import ChangePasswordView, UserBrowseHistoryView
urlpatterns = [
    path('usernames/<username:username>/count/', UsernameCountView.as_view()),
    path('mobiles/<mobile:mobile>/count/', MobileCountView.as_view()),
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('logout/', LogoutView.as_view()),
    path('info/', CenterView.as_view()),
    path('emails/', EmailView.as_view()),
    path('emails/verification/', EmailVerifyView.as_view()),
    path('addresses/create/', AddressCreateView.as_view()),
    path('addresses/', AddressView.as_view()),
    path('addresses/<address_id>/', UpdateDestroyAddressView.as_view()),
    path('addresses/<address_id>/default/', DefaultAddressView.as_view()),
    path('addresses/<address_id>/title/', UpdateTitleAddressView.as_view()),
    path('password/', ChangePasswordView.as_view()),
    path('browse_histories/', UserBrowseHistoryView.as_view()),

]
