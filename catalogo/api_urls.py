from django.urls import path
from .views import (
    ComicDetailAPIView,
    ComicListAPIView,
    EditorialListAPIView,
    ReservaDetailAPIView,
    ReservaListCreateAPIView,
)

urlpatterns = [
    path('editoriales/', EditorialListAPIView.as_view(), name='api_editoriales'),
    path('comics/', ComicListAPIView.as_view(), name='api_comics'),
    path('comics/<int:pk>/', ComicDetailAPIView.as_view(), name='api_comic_detalle'),
    path('reservas/', ReservaListCreateAPIView.as_view(), name='api_reservas'),
    path('reservas/<int:pk>/', ReservaDetailAPIView.as_view(), name='api_reserva_detalle'),
]