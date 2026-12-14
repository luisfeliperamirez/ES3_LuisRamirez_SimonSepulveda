from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from .views import ComicView, EditorialView

app_name = 'catalogo'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('reservas/', views.mis_reservas, name='reservas'),
    path('registro/', views.registro, name='registro'),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='login.html',
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('comic/<int:comic_id>/', views.detalle_comic, name='detalle_comic'),
    path('comic/<int:comic_id>/comprar/', views.comprar, name='comprar'),
    path('reserva/<uuid:codigo>/comprobante/', views.comprobante, name='comprobante'),
    path('comic/', ComicView.as_view(), name='comic'),
    path('editorial/', EditorialView.as_view(), name='editorial'),

]