from django.urls import path
from . import views

app_name = 'management'

urlpatterns = [
    path('', views.floor_plan, name='floor_plan'),
    path('book/<int:space_id>/', views.book_space, name='book_space'),
]
