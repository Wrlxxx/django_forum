from django.urls import path
from . import views

app_name = 'forum'

urlpatterns = [
    path('', views.home, name='home'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    path('topic/<int:topic_id>/', views.topic_detail, name='topic_detail'),
    path('category/<slug:category_slug>/create_topic/', views.create_topic, name='create_topic'),
    path('topic/<int:topic_id>/delete/', views.delete_topic, name='delete_topic'),
    path('comment/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
]