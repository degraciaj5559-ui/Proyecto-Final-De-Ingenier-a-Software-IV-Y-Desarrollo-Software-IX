from django import forms
from .models import Carrera, Grupo, Asignatura, HorarioDia, Anio


class AnioForm(forms.ModelForm):
    class Meta:
        model = Anio
        fields = ['numero']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['numero'].widget.attrs['class'] = 'form-control'
        self.fields['numero'].label = 'Número de año'


class CarreraForm(forms.ModelForm):
    class Meta:
        model = Carrera
        fields = [
            'codigo', 'nombre', 'descripcion', 'perfil_academico', 'facultad', 'periodo', 'activa',
            'total_creditos_oficial', 'vigente_desde_texto', 'duracion_texto',
            'titulo_intermedio_texto', 'requisitos_graduacion_texto',
            'aprobacion_y_modificaciones_texto',
        ]
        widgets = {
            'descripcion':      forms.Textarea(attrs={'rows': 3}),
            'perfil_academico': forms.Textarea(attrs={'rows': 4}),
            'requisitos_graduacion_texto': forms.Textarea(attrs={'rows': 3}),
            'aprobacion_y_modificaciones_texto': forms.Textarea(attrs={'rows': 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from cursos.models import PeriodoAcademico
        from facultades.models import Facultad
        self.fields['periodo'].queryset = PeriodoAcademico.objects.all().order_by('-fecha_inicio')
        self.fields['periodo'].required = False
        self.fields['periodo'].empty_label = '-- Sin período asignado --'
        self.fields['facultad'].queryset = Facultad.objects.filter(activa=True)
        self.fields['facultad'].required = False
        self.fields['facultad'].empty_label = '-- Sin facultad --'
        for name, f in self.fields.items():
            if not isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs['class'] = 'form-control'


class GrupoForm(forms.ModelForm):
    class Meta:
        model = Grupo
        fields = ['codigo', 'carrera', 'anio', 'turno', 'activo']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, f in self.fields.items():
            if not isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs['class'] = 'form-control'


class AsignaturaForm(forms.ModelForm):
    class Meta:
        model = Asignatura
        fields = ['codigo', 'nombre', 'descripcion', 'creditos', 'carrera', 'anio', 'prerequisitos']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'prerequisitos': forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, f in self.fields.items():
            if not isinstance(f.widget, (forms.CheckboxInput, forms.CheckboxSelectMultiple)):
                f.widget.attrs['class'] = 'form-control'


class HorarioDiaForm(forms.ModelForm):
    class Meta:
        model = HorarioDia
        fields = ['dia', 'hora_inicio', 'hora_fin', 'aula']
        widgets = {
            'hora_inicio': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'hora_fin':    forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, f in self.fields.items():
            if name not in ['hora_inicio', 'hora_fin']:
                f.widget.attrs['class'] = 'form-control'
