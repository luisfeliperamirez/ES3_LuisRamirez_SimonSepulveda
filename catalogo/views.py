from django.db import transaction
from django.db.models import F
from django.shortcuts import render, get_object_or_404, redirect

from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import RegistroForm, ReservaForm
from .models import Comic, Editorial, Reserva

from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import ComicSerializer, EditorialSerializer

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


class ComicView(APIView):
    def get(self, request):
        comic = Comic.objects.all()
        serializer = ComicSerializer(comic, many = True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ComicSerializer(data = request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

class EditorialView(APIView):
    def get(self, request):
            editorial = Editorial.objects.all()
            serializer = EditorialSerializer(editorial, many = True)
            return Response(serializer.data)

    def post(self, request):
            serializer = EditorialSerializer(data = request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=201)
            return Response(serializer.errors, status=400)