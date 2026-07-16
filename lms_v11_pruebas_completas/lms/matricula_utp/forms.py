from django import forms
from .models import Beca, Pago, MetodoPago


class BecaForm(forms.ModelForm):
    class Meta:
        model = Beca
        fields = ['estudiante', 'periodo', 'tipo', 'porcentaje_cobertura',
                  'fecha_otorgamiento', 'documento_respaldo', 'activa']
        widgets = {
            'fecha_otorgamiento': forms.DateInput(attrs={'type': 'date'}),
        }


class PagoForm(forms.ModelForm):
    metodo = forms.ModelChoiceField(queryset=MetodoPago.objects.all(), empty_label='Selecciona un método')

    class Meta:
        model = Pago
        fields = ['metodo', 'referencia', 'comprobante']
