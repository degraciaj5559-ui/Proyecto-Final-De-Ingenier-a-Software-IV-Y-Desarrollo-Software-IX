from decimal import Decimal
from django.db import migrations


METODOS_PAGO = [
    ('tarjeta', 'Tarjeta de crédito/débito', 1),
    ('banco', 'Transferencia/depósito bancario', 2),
    ('billetera', 'Billetera electrónica', 3),
    ('efectivo', 'Efectivo en caja', 4),
]

ESTADOS_PAGO = [
    ('pendiente', 'Pendiente', 1),
    ('aprobado', 'Aprobado', 2),
    ('rechazado', 'Rechazado', 3),
]

TIPOS_BECA = [
    ('excelencia', 'Beca de excelencia académica', Decimal('50'), 1),
    ('deportiva', 'Beca deportiva', Decimal('25'), 2),
    ('necesidad', 'Beca por necesidad económica', Decimal('75'), 3),
    ('trabajador', 'Descuento a trabajador/familiar', Decimal('20'), 4),
    ('completa', 'Beca completa', Decimal('100'), 5),
]


def seed(apps, schema_editor):
    MetodoPago = apps.get_model('matricula_utp', 'MetodoPago')
    EstadoPago = apps.get_model('matricula_utp', 'EstadoPago')
    TipoBeca = apps.get_model('matricula_utp', 'TipoBeca')

    for codigo, nombre, orden in METODOS_PAGO:
        MetodoPago.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})
    for codigo, nombre, orden in ESTADOS_PAGO:
        EstadoPago.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})
    for codigo, nombre, porcentaje, orden in TIPOS_BECA:
        TipoBeca.objects.get_or_create(
            codigo=codigo, defaults={'nombre': nombre, 'porcentaje_default': porcentaje, 'orden': orden}
        )


def unseed(apps, schema_editor):
    MetodoPago = apps.get_model('matricula_utp', 'MetodoPago')
    EstadoPago = apps.get_model('matricula_utp', 'EstadoPago')
    TipoBeca = apps.get_model('matricula_utp', 'TipoBeca')
    MetodoPago.objects.filter(codigo__in=[m[0] for m in METODOS_PAGO]).delete()
    EstadoPago.objects.filter(codigo__in=[e[0] for e in ESTADOS_PAGO]).delete()
    TipoBeca.objects.filter(codigo__in=[t[0] for t in TIPOS_BECA]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('matricula_utp', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
