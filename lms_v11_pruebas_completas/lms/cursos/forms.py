from django import forms
from .models import Curso, Matricula, PeriodoAcademico
from academico.models import Carrera, Anio, Grupo


class PeriodoAcademicoForm(forms.ModelForm):
    class Meta:
        model = PeriodoAcademico
        fields = ['nombre', 'fecha_inicio', 'fecha_fin', 'activo']
        widgets = {
            'fecha_inicio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_fin':    forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, f in self.fields.items():
            if name not in ['fecha_inicio', 'fecha_fin']:
                if not isinstance(f.widget, forms.CheckboxInput):
                    f.widget.attrs['class'] = 'form-control'


class CursoForm(forms.ModelForm):
    # Campo libre para nombre del docente (además del FK)
    docente_nombre_manual = forms.CharField(
        required=False,
        label='Nombre del docente (texto libre)',
        help_text='Escribe el nombre si el docente aún no tiene cuenta en el sistema.',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Prof. Manuel Estévez Ríos'
        })
    )

    class Meta:
        model = Curso
        fields = [
            'codigo', 'nombre', 'descripcion', 'creditos',
            'docente', 'docente_nombre_manual',
            'periodo', 'asignatura', 'grupo',
            'horario', 'cupo_maximo', 'activo',
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        # Filtros opcionales pasados desde la vista
        anio_id    = kwargs.pop('anio_id', None)
        carrera_id = kwargs.pop('carrera_id', None)
        turno      = kwargs.pop('turno', None)
        grupo_id   = kwargs.pop('grupo_id', None)

        super().__init__(*args, **kwargs)

        # Filtrar grupos según los filtros seleccionados
        grupos_qs = Grupo.objects.select_related('carrera', 'anio').filter(activo=True)
        if anio_id:
            grupos_qs = grupos_qs.filter(anio_id=anio_id)
        if carrera_id:
            grupos_qs = grupos_qs.filter(carrera_id=carrera_id)
        if turno:
            grupos_qs = grupos_qs.filter(turno=turno)
        if grupo_id:
            grupos_qs = grupos_qs.filter(pk=grupo_id)
        self.fields['grupo'].queryset = grupos_qs

        # Usuarios docentes
        from usuarios.models import Usuario
        self.fields['docente'].queryset = Usuario.objects.filter(rol='docente').order_by('last_name')
        self.fields['docente'].required = False
        self.fields['docente'].empty_label = '-- Seleccionar docente (opcional) --'

        for name, f in self.fields.items():
            if name == 'docente_nombre_manual':
                continue
            if not isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Guardar nombre manual si no se eligió docente del sistema
        nombre_manual = self.cleaned_data.get('docente_nombre_manual', '').strip()
        if nombre_manual and not instance.docente:
            instance.docente_nombre_manual = nombre_manual
        if commit:
            instance.save()
            self.save_m2m()
        return instance


class MatriculaForm(forms.ModelForm):
    class Meta:
        model = Matricula
        fields = ['estudiante', 'curso']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from usuarios.models import Usuario
        self.fields['estudiante'].queryset = Usuario.objects.filter(rol='estudiante')
        for f in self.fields.values():
            f.widget.attrs['class'] = 'form-control'
