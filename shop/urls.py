from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('buy/<int:product_id>/', views.PurchaseCreate.as_view(), name='buy'),
    path('accounts/register/', views.register_user, name='register'),
    path('accounts/login/', views.LoginUser.as_view(), name='login'),
    path('accounts/logout/', views.logout_user, name='logout'),
]
