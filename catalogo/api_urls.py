from django.urls import path
from .views import ComicDetailAPIView, ComicListAPIView, EditorialListAPIView

urlpatterns = [
    path('editoriales/', EditorialListAPIView.as_view(), name='api_editoriales'),
    path('comics/', ComicListAPIView.as_view(), name='api_comics'),
    path('comics/<int:pk>/', ComicDetailAPIView.as_view(), name='api_comic_detalle'),
]