from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
    path('items/create/', views.item_create, name='item_create'),
    path('items/<int:pk>/edit/', views.item_update, name='item_update'),
    path('items/<int:pk>/delete/', views.item_delete, name='item_delete'),
    path('items/<int:pk>/upvote/', views.upvote, name='upvote'),
    path('items/<int:pk>/downvote/', views.downvote, name='downvote'),
    path('comments/<int:pk>/edit/', views.comment_update, name='comment_update'),
    path('comments/<int:pk>/delete/', views.comment_delete, name='comment_delete'),
    path('comments/<int:pk>/upvote/', views.comment_upvote, name='comment_upvote'),
    path('comments/<int:pk>/downvote/', views.comment_downvote, name='comment_downvote'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/<str:username>/', views.profile_view, name='user_profile'),
]