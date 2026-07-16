from django import forms
from .models import Evaluacion, Calificacion


class EvaluacionForm(forms.ModelForm):
    class Meta:
        model = Evaluacion
        fields = ['curso', 'titulo', 'descripcion', 'tipo', 'porcentaje', 'fecha_entrega']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'fecha_entrega': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and user.is_docente():
            from cursos.models import Curso
            self.fields['curso'].queryset = Curso.objects.filter(docente=user, activo=True)
        for name, field in self.fields.items():
            if name != 'fecha_entrega':
                field.widget.attrs['class'] = 'form-control'


class CalificacionForm(forms.ModelForm):
    class Meta:
        model = Calificacion
        fields = ['nota', 'comentario']
        widgets = {
            'comentario': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nota'].widget.attrs['class'] = 'form-control'
        self.fields['nota'].widget.attrs.update({'min': '0', 'max': '100', 'step': '0.01'})


class CalificacionBulkForm(forms.Form):
    """Formulario para registrar calificaciones de múltiples estudiantes a la vez."""
    def __init__(self, *args, evaluacion=None, **kwargs):
        super().__init__(*args, **kwargs)
        if evaluacion:
            from cursos.models import Matricula
            matriculas = Matricula.objects.filter(
                curso=evaluacion.curso, activa=True
            ).select_related('estudiante')
            for m in matriculas:
                key = f'nota_{m.estudiante.pk}'
                existing = Calificacion.objects.filter(
                    evaluacion=evaluacion, estudiante=m.estudiante
                ).first()
                self.fields[key] = forms.DecimalField(
                    label=m.estudiante.get_full_name(),
                    min_value=0, max_value=100, decimal_places=2,
                    required=False,
                    initial=existing.nota if existing else None,
                    widget=forms.NumberInput(attrs={
                        'class': 'form-control', 'step': '0.01',
                        'min': '0', 'max': '100'
                    })
                )
