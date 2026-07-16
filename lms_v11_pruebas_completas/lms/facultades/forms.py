from django import forms
from .models import Facultad


class FacultadForm(forms.ModelForm):
    class Meta:
        model = Facultad
        fields = ['codigo', 'nombre', 'descripcion', 'mision', 'vision', 'imagen_url', 'activa']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'mision':      forms.Textarea(attrs={'rows': 3}),
            'vision':      forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, f in self.fields.items():
            if not isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs['class'] = 'form-control'
        self.fields['imagen_url'].required = False
        self.fields['mision'].required = False
        self.fields['vision'].required = False
