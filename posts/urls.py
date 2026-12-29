from django.urls import path
from . import views


urlpatterns = [
    path('', views.feed, name='home'),
    path('posts/create/', views.create_post, name='create_post'),
    path('posts/<int:post_id>/like/', views.toggle_like, name='toggle_like'),
    path('posts/<int:post_id>/comments/', views.add_comment, name='add_comment'),
]
