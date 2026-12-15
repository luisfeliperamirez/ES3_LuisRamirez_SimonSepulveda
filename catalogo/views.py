from django.db import transaction
from django.db.models import F
from django.shortcuts import render, get_object_or_404, redirect

from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import RegistroForm, ReservaForm
from .models import Comic, Editorial, Reserva

from rest_framework import generics, serializers as drf_serializers
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated, SAFE_METHODS
from .serializers import ComicSerializer, EditorialSerializer, ReservaSerializer

def registro(request):
    if request.user.is_authenticated:
        return redirect('catalogo:inicio')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cuenta creada exitosamente. Inicia sesión para continuar.')
            return redirect('catalogo:login')
    else:
        form = RegistroForm()

    return render(request, 'registro.html', {'form': form})


def inicio(request):
    comics = Comic.objects.filter(disponible=True).select_related('editorial')
    editoriales = Editorial.objects.all()

    q = request.GET.get('q', '').strip()
    editorial_id = request.GET.get('editorial', '').strip()
    editorial_seleccionada = None

    if q:
        comics = comics.filter(titulo__icontains=q)

    if editorial_id.isdigit():
        editorial_seleccionada = int(editorial_id)
        comics = comics.filter(editorial_id=editorial_seleccionada)

    return render(request, 'catalogo/inicio.html', {
        'comics': comics,
        'editoriales': editoriales,
        'q': q,
        'editorial_seleccionada': editorial_seleccionada,
    })


def detalle_comic(request, comic_id):
    comic = get_object_or_404(
        Comic.objects.select_related('editorial'),
        pk=comic_id,
        disponible=True,
    )
    return render(request, 'catalogo/detalle.html', {
        'comic': comic,
    })


@login_required
def comprar(request, comic_id):
    comic = get_object_or_404(
        Comic.objects.select_related('editorial'),
        pk=comic_id,
        disponible=True,
    )

    if request.method == 'POST':
        with transaction.atomic():
            comic = get_object_or_404(
                Comic.objects.select_for_update().select_related('editorial'),
                pk=comic_id,
                disponible=True,
            )
            if comic.stock > 0:
                form = ReservaForm(request.POST, stock=comic.stock)
                if form.is_valid():
                    cuenta = getattr(request.user, 'cuenta', None)
                    reserva = form.save(commit=False)
                    reserva.usuario = request.user
                    reserva.nombre_cliente = (
                        cuenta.nombre if cuenta else (request.user.first_name or request.user.username)
                    )
                    reserva.correo = (
                        cuenta.correo if cuenta else (request.user.email or f"{request.user.username}@tienda.cl")
                    )
                    reserva.comic = comic
                    reserva.save()

                    comic.stock -= reserva.cantidad_ejemplares
                    comic.save(update_fields=['stock'])
                    return redirect('catalogo:comprobante', codigo=reserva.codigo)
            else:
                form = None
    else:
        form = ReservaForm(stock=comic.stock) if comic.stock > 0 else None

    return render(request, 'comprar.html', {
        'comic': comic,
        'form': form,
    })


@login_required
def mis_reservas(request):
    reservas = (
        Reserva.objects.filter(usuario=request.user)
        .select_related('comic', 'comic__editorial')
        .annotate(total=F('cantidad_ejemplares') * F('comic__precio'))
        .order_by('-fecha_reserva')
    )
    return render(request, 'reservas.html', {
        'reservas': reservas,
    })


@login_required
def comprobante(request, codigo):
    reserva = get_object_or_404(
        Reserva.objects.select_related('comic', 'comic__editorial'),
        codigo=codigo,
        usuario=request.user,
    )
    total = reserva.cantidad_ejemplares * reserva.comic.precio
    return render(request, 'catalogo/comprobante.html', {
        'reserva': reserva,
        'total': total,
    })


class EditorialListAPIView(generics.ListAPIView):
    queryset = Editorial.objects.all()
    serializer_class = EditorialSerializer
    permission_classes = [AllowAny]


class ComicListAPIView(generics.ListAPIView):
    serializer_class = ComicSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Comic.objects.filter(disponible=True).select_related('editorial')
        editorial = self.request.query_params.get('editorial', '').strip()
        buscar = self.request.query_params.get('buscar', '').strip()

        if editorial.isdigit():
            queryset = queryset.filter(editorial_id=int(editorial))
        elif editorial:
            queryset = queryset.filter(editorial__nombre__iexact=editorial)

        if buscar:
            queryset = queryset.filter(titulo__icontains=buscar)

        return queryset


class IsStaffOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method.lower() not in view.http_method_names:
            return True
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class ComicDetailAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = ComicSerializer
    permission_classes = [IsStaffOrReadOnly]
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_queryset(self):
        queryset = Comic.objects.select_related('editorial')
        if self.request.user.is_authenticated and self.request.user.is_staff:
            return queryset
        return queryset.filter(disponible=True)


class ReservaListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ReservaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Reserva.objects.filter(usuario=self.request.user)
            .select_related('comic', 'usuario')
            .order_by('-fecha_reserva')
        )

    def perform_create(self, serializer):
        usuario = self.request.user
        cuenta = getattr(usuario, 'cuenta', None)
        nombre_cliente = (
            cuenta.nombre if cuenta else (usuario.first_name or usuario.username)
        )
        correo = (
            cuenta.correo if cuenta else (usuario.email or f"{usuario.username}@tienda.cl")
        )

        with transaction.atomic():
            comic = Comic.objects.select_for_update().get(
                pk=serializer.validated_data['comic'].pk
            )
            cantidad = serializer.validated_data['cantidad_ejemplares']

            if not comic.disponible:
                raise drf_serializers.ValidationError({
                    'comic': 'El cómic seleccionado no está disponible para reserva.'
                })
            if comic.stock == 0:
                raise drf_serializers.ValidationError({
                    'comic': 'El cómic seleccionado se encuentra agotado.'
                })
            if cantidad > comic.stock:
                raise drf_serializers.ValidationError({
                    'cantidad_ejemplares': f'Stock insuficiente. Solo quedan {comic.stock} ejemplar(es) disponible(s).'
                })

            serializer.save(
                usuario=usuario,
                nombre_cliente=nombre_cliente,
                correo=correo,
            )
            comic.stock -= cantidad
            comic.save(update_fields=['stock'])


class ReservaDetailAPIView(generics.RetrieveAPIView):
    serializer_class = ReservaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Reserva.objects.filter(usuario=self.request.user).select_related('comic', 'usuario')