import re
from rest_framework import serializers
from .models import Comic, Editorial, Reserva

  
class EditorialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Editorial
        fields = ('id', 'nombre')


class ComicSerializer(serializers.ModelSerializer):
    editorial = serializers.CharField(source='editorial.nombre', read_only=True)
    agotado = serializers.SerializerMethodField()

    class Meta:
        model = Comic
        fields = (
            'id',
            'titulo',
            'editorial',
            'numero_tomo',
            'autor',
            'sinopsis',
            'precio',
            'tapa_dura',
            'stock',
            'agotado',
            'disponible',
            'portada',
        )
        read_only_fields = (
            'id',
            'titulo',
            'editorial',
            'numero_tomo',
            'autor',
            'sinopsis',
            'tapa_dura',
            'agotado',
            'portada',
        )

    def get_agotado(self, obj):
        return obj.stock == 0

    def validate(self, attrs):
        if self.instance is not None:
            allowed_fields = {'precio', 'stock', 'disponible'}
            invalid_fields = set(self.initial_data.keys()) - allowed_fields
            if invalid_fields:
                raise serializers.ValidationError(
                    f"Solo se permite modificar: {', '.join(sorted(allowed_fields))}."
                )
        return attrs


class ReservaSerializer(serializers.ModelSerializer):
    RUT_PATTERN = r'^(?:\d{7,8}|\d{1,2}\.\d{3}\.\d{3})-[\dKk]$'

    usuario = serializers.CharField(source='usuario.username', read_only=True)
    comic_titulo = serializers.CharField(source='comic.titulo', read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Reserva
        fields = (
            'id',
            'codigo',
            'usuario',
            'comic',
            'comic_titulo',
            'nombre_cliente',
            'correo',
            'rut',
            'cantidad_ejemplares',
            'total',
            'fecha_reserva',
        )
        read_only_fields = (
            'id',
            'codigo',
            'usuario',
            'comic_titulo',
            'nombre_cliente',
            'correo',
            'total',
            'fecha_reserva',
        )

    def get_total(self, obj):
        return obj.cantidad_ejemplares * obj.comic.precio

    def validate_rut(self, value):
        rut = value.strip().upper()
        if not re.fullmatch(self.RUT_PATTERN, rut):
            raise serializers.ValidationError(
                'Formato de RUT inválido. Usa puntos y guion (ejemplo: 12.345.678-5).'
            )

        cuerpo, dv_ingresado = rut.split('-')
        cuerpo_limpio = cuerpo.replace('.', '')

        suma = 0
        multiplicador = 2
        for digito in reversed(cuerpo_limpio):
            suma += int(digito) * multiplicador
            multiplicador = 2 if multiplicador == 7 else multiplicador + 1

        resto = 11 - (suma % 11)
        if resto == 11:
            dv_esperado = '0'
        elif resto == 10:
            dv_esperado = 'K'
        else:
            dv_esperado = str(resto)

        if dv_ingresado != dv_esperado:
            raise serializers.ValidationError('El dígito verificador del RUT no es válido.')

        cuerpo_formateado = f"{int(cuerpo_limpio):,}".replace(',', '.')
        return f"{cuerpo_formateado}-{dv_esperado}"

    def validate_cantidad_ejemplares(self, value):
        if value < 1 or value > 3:
            raise serializers.ValidationError('La cantidad debe estar entre 1 y 3 ejemplares.')
        return value

    def validate_comic(self, comic):
        if not comic.disponible:
            raise serializers.ValidationError('El cómic seleccionado no está disponible para reserva.')
        if comic.stock == 0:
            raise serializers.ValidationError('El cómic seleccionado se encuentra agotado.')
        return comic

    def validate(self, attrs):
        comic = attrs.get('comic')
        cantidad = attrs.get('cantidad_ejemplares')
        if comic and cantidad and cantidad > comic.stock:
            raise serializers.ValidationError({
                'cantidad_ejemplares': f'Stock insuficiente. Solo quedan {comic.stock} ejemplar(es) disponible(s).'
            })
        return attrs