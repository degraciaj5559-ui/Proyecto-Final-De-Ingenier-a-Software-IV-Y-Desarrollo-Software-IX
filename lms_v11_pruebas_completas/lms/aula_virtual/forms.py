from django import forms
from django.forms import inlineformset_factory
from .models import (
    Tema, Recurso, Tarea, EntregaTarea,
    Foro, Discusion, MensajeForo,
    Cuestionario, Pregunta, OpcionPregunta,
    EventoCalendario, MensajePrivado,
    SesionAsistencia, RegistroAsistencia,
    TerminoGlosario, Rubrica, CriterioRubrica,
    Taller, EntregaTaller,
    GrupoCurso, RequisitoAcceso,
    SesionVirtual,
)


def _bootstrap(fields, skip=()):
    for name, f in fields.items():
        if name in skip:
            continue
        if not isinstance(f.widget, (forms.CheckboxInput,)):
            f.widget.attrs['class'] = 'form-control'


class TemaForm(forms.ModelForm):
    class Meta:
        model = Tema
        fields = ['titulo', 'descripcion', 'orden']
        widgets = {'descripcion': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class RecursoForm(forms.ModelForm):
    class Meta:
        model = Recurso
        fields = ['titulo', 'descripcion', 'tipo', 'archivo', 'url_externa', 'contenido_html', 'orden']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 2}),
            'contenido_html': forms.Textarea(attrs={'rows': 8, 'id': 'id_contenido_html'}),
        }
        help_texts = {
            'archivo': 'Para tipo "Paquete interactivo": sube un .zip (paquete SCORM o exportación H5P standalone).',
            'contenido_html': 'Solo para tipo "Página". Usa el editor de arriba.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class TareaForm(forms.ModelForm):
    # Campos libres para crear un Tema o una Rúbrica nuevos al vuelo,
    # sin necesidad de haberlos creado antes desde otra pantalla.
    tema_manual = forms.CharField(
        required=False,
        label='O escribir un tema nuevo',
        help_text='Si el tema no existe todavía, escríbelo aquí y se creará automáticamente.',
        widget=forms.TextInput(attrs={'placeholder': 'Ej: Semana 1 — Introducción'})
    )
    rubrica_manual = forms.CharField(
        required=False,
        label='O escribir una rúbrica nueva',
        help_text='Si la rúbrica no existe todavía, escribe su nombre y se creará (podrás agregarle criterios después).',
        widget=forms.TextInput(attrs={'placeholder': 'Ej: Rúbrica de ensayo argumentativo'})
    )

    class Meta:
        model = Tarea
        fields = [
            'tema', 'tema_manual', 'evaluacion', 'rubrica', 'rubrica_manual',
            'titulo', 'instrucciones', 'archivo_adjunto',
            'puntos_maximos', 'fecha_entrega', 'permite_entrega_tardia',
        ]
        widgets = {
            'instrucciones': forms.Textarea(attrs={'rows': 3}),
            'fecha_entrega': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, curso=None, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.curso = curso
        self.usuario = usuario
        if curso is not None:
            self.fields['tema'].queryset = Tema.objects.filter(curso=curso)
            self.fields['tema'].empty_label = None
            self.fields['evaluacion'].queryset = curso.evaluaciones.all()
            self.fields['rubrica'].queryset = Rubrica.objects.filter(curso=curso)
            self.fields['rubrica'].empty_label = None
        self.fields['tema'].required = False
        self.fields['evaluacion'].required = False
        self.fields['rubrica'].required = False
        self.fields['fecha_entrega'].input_formats = ['%Y-%m-%dT%H:%M']
        _bootstrap(self.fields, skip=('permite_entrega_tardia',))

    def save(self, commit=True):
        instance = super().save(commit=False)

        tema_manual = self.cleaned_data.get('tema_manual', '').strip()
        if tema_manual and not instance.tema and self.curso is not None:
            tema_obj, _ = Tema.objects.get_or_create(curso=self.curso, titulo=tema_manual)
            instance.tema = tema_obj

        rubrica_manual = self.cleaned_data.get('rubrica_manual', '').strip()
        if rubrica_manual and not instance.rubrica and self.curso is not None:
            rubrica_obj, _ = Rubrica.objects.get_or_create(
                curso=self.curso, nombre=rubrica_manual,
                defaults={'creado_por': self.usuario},
            )
            instance.rubrica = rubrica_obj

        if commit:
            instance.save()
            self.save_m2m()
        return instance


class EntregaTareaForm(forms.ModelForm):
    class Meta:
        model = EntregaTarea
        fields = ['archivo', 'comentario_estudiante']
        widgets = {'comentario_estudiante': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class CalificarEntregaForm(forms.ModelForm):
    class Meta:
        model = EntregaTarea
        fields = ['nota', 'comentario_docente']
        widgets = {'comentario_docente': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class ForoForm(forms.ModelForm):
    class Meta:
        model = Foro
        fields = ['titulo', 'descripcion']
        widgets = {'descripcion': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class DiscusionForm(forms.ModelForm):
    mensaje_inicial = forms.CharField(widget=forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}), label='Mensaje')

    class Meta:
        model = Discusion
        fields = ['titulo']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class MensajeForoForm(forms.ModelForm):
    class Meta:
        model = MensajeForo
        fields = ['contenido']
        widgets = {'contenido': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Escribe tu respuesta...'})}


class CuestionarioForm(forms.ModelForm):
    tema_manual = forms.CharField(
        required=False,
        label='O escribir un tema nuevo',
        help_text='Si el tema no existe todavía, escríbelo aquí y se creará automáticamente.',
        widget=forms.TextInput(attrs={'placeholder': 'Ej: Semana 1 — Introducción'})
    )

    class Meta:
        model = Cuestionario
        fields = [
            'tema', 'tema_manual', 'evaluacion', 'titulo', 'descripcion', 'fecha_inicio', 'fecha_fin',
            'tiempo_limite_minutos', 'intentos_permitidos', 'publicado',
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 2}),
            'fecha_inicio': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'fecha_fin': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, curso=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.curso = curso
        if curso is not None:
            self.fields['tema'].queryset = Tema.objects.filter(curso=curso)
            self.fields['tema'].empty_label = None
            self.fields['evaluacion'].queryset = curso.evaluaciones.all()
        self.fields['tema'].required = False
        self.fields['evaluacion'].required = False
        for fname in ('fecha_inicio', 'fecha_fin'):
            self.fields[fname].required = False
            self.fields[fname].input_formats = ['%Y-%m-%dT%H:%M']
        _bootstrap(self.fields, skip=('publicado',))

    def save(self, commit=True):
        instance = super().save(commit=False)

        tema_manual = self.cleaned_data.get('tema_manual', '').strip()
        if tema_manual and not instance.tema and self.curso is not None:
            tema_obj, _ = Tema.objects.get_or_create(curso=self.curso, titulo=tema_manual)
            instance.tema = tema_obj

        if commit:
            instance.save()
            self.save_m2m()
        return instance


class PreguntaForm(forms.ModelForm):
    class Meta:
        model = Pregunta
        fields = ['texto', 'tipo', 'puntos', 'orden']
        widgets = {'texto': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


OpcionFormSet = inlineformset_factory(
    Pregunta, OpcionPregunta,
    fields=['texto', 'es_correcta'],
    extra=4, can_delete=True,
)


class EventoCalendarioForm(forms.ModelForm):
    class Meta:
        model = EventoCalendario
        fields = ['curso', 'titulo', 'descripcion', 'tipo', 'fecha_inicio', 'fecha_fin', 'todo_el_dia']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 2}),
            'fecha_inicio': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'fecha_fin': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, cursos_qs=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cursos_qs is not None:
            self.fields['curso'].queryset = cursos_qs
        self.fields['curso'].required = False
        self.fields['fecha_fin'].required = False
        for fname in ('fecha_inicio', 'fecha_fin'):
            self.fields[fname].input_formats = ['%Y-%m-%dT%H:%M']
        _bootstrap(self.fields, skip=('todo_el_dia',))


class MensajePrivadoForm(forms.ModelForm):
    class Meta:
        model = MensajePrivado
        fields = ['contenido']
        widgets = {'contenido': forms.Textarea(attrs={
            'rows': 2, 'class': 'form-control', 'placeholder': 'Escribe un mensaje...'
        })}


class SesionAsistenciaForm(forms.ModelForm):
    class Meta:
        model = SesionAsistencia
        fields = ['fecha', 'tema']
        widgets = {'fecha': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, curso=None, **kwargs):
        super().__init__(*args, **kwargs)
        if curso is not None:
            self.fields['tema'].queryset = Tema.objects.filter(curso=curso)
        self.fields['tema'].required = False
        _bootstrap(self.fields)


RegistroAsistenciaFormSet = inlineformset_factory(
    SesionAsistencia, RegistroAsistencia,
    fields=['estudiante', 'estado', 'observacion'],
    extra=0, can_delete=False,
)


# ══════════════════════════════════════════════════════════════════
# Glosario
# ══════════════════════════════════════════════════════════════════

class TerminoGlosarioForm(forms.ModelForm):
    class Meta:
        model = TerminoGlosario
        fields = ['termino', 'definicion']
        widgets = {'definicion': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


# ══════════════════════════════════════════════════════════════════
# Rúbricas
# ══════════════════════════════════════════════════════════════════

class RubricaForm(forms.ModelForm):
    class Meta:
        model = Rubrica
        fields = ['nombre']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class CriterioRubricaForm(forms.ModelForm):
    class Meta:
        model = CriterioRubrica
        fields = ['nombre', 'descripcion', 'puntos_maximos', 'orden']
        widgets = {'descripcion': forms.Textarea(attrs={'rows': 1})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


CriterioFormSet = inlineformset_factory(
    Rubrica, CriterioRubrica, form=CriterioRubricaForm,
    fields=['nombre', 'descripcion', 'puntos_maximos', 'orden'],
    extra=3, can_delete=True,
)


class CalificacionRubricaForm(forms.Form):
    """Formulario dinámico: un DecimalField por cada criterio de la
    rúbrica, más un comentario general. Se construye en tiempo de
    ejecución porque el número de criterios varía por rúbrica."""
    comentario_docente = forms.CharField(
        required=False, widget=forms.Textarea(attrs={'rows': 2, 'class': 'form-control'})
    )

    def __init__(self, *args, criterios=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.criterios = list(criterios or [])
        for c in self.criterios:
            self.fields[f'criterio_{c.id}'] = forms.DecimalField(
                label=f"{c.nombre} (máx. {c.puntos_maximos})",
                min_value=0, max_value=c.puntos_maximos, initial=0,
                widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'})
            )

    def puntos_por_criterio(self):
        return {c.id: self.cleaned_data[f'criterio_{c.id}'] for c in self.criterios}


# ══════════════════════════════════════════════════════════════════
# Talleres (evaluación por pares)
# ══════════════════════════════════════════════════════════════════

class TallerForm(forms.ModelForm):
    class Meta:
        model = Taller
        fields = [
            'tema', 'evaluacion', 'rubrica', 'titulo', 'instrucciones',
            'fecha_entrega', 'fecha_fin_revision', 'revisiones_por_estudiante',
        ]
        widgets = {
            'instrucciones': forms.Textarea(attrs={'rows': 3}),
            'fecha_entrega': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'fecha_fin_revision': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, curso=None, **kwargs):
        super().__init__(*args, **kwargs)
        if curso is not None:
            self.fields['tema'].queryset = Tema.objects.filter(curso=curso)
            self.fields['evaluacion'].queryset = curso.evaluaciones.all()
            self.fields['rubrica'].queryset = Rubrica.objects.filter(curso=curso)
        self.fields['tema'].required = False
        self.fields['evaluacion'].required = False
        for fname in ('fecha_entrega', 'fecha_fin_revision'):
            self.fields[fname].input_formats = ['%Y-%m-%dT%H:%M']
        _bootstrap(self.fields)


class EntregaTallerForm(forms.ModelForm):
    class Meta:
        model = EntregaTaller
        fields = ['archivo', 'texto']
        widgets = {'texto': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class RevisionParForm(forms.Form):
    """Igual que CalificacionRubricaForm pero para revisiones entre
    pares (misma rúbrica del taller)."""
    comentario_general = forms.CharField(
        required=False, widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'})
    )

    def __init__(self, *args, criterios=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.criterios = list(criterios or [])
        for c in self.criterios:
            self.fields[f'criterio_{c.id}'] = forms.DecimalField(
                label=f"{c.nombre} (máx. {c.puntos_maximos})",
                min_value=0, max_value=c.puntos_maximos, initial=0,
                widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5'})
            )

    def puntos_por_criterio(self):
        return {c.id: self.cleaned_data[f'criterio_{c.id}'] for c in self.criterios}


# ══════════════════════════════════════════════════════════════════
# Grupos del curso
# ══════════════════════════════════════════════════════════════════

class GrupoCursoForm(forms.ModelForm):
    class Meta:
        model = GrupoCurso
        fields = ['nombre']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


# ══════════════════════════════════════════════════════════════════
# Restricciones de acceso
# ══════════════════════════════════════════════════════════════════

class RequisitoAccesoForm(forms.ModelForm):
    class Meta:
        model = RequisitoAcceso
        fields = ['cuestionario_requisito', 'nota_minima']

    def __init__(self, *args, curso=None, **kwargs):
        super().__init__(*args, **kwargs)
        if curso is not None:
            self.fields['cuestionario_requisito'].queryset = curso.cuestionarios.all()
        _bootstrap(self.fields)


# ══════════════════════════════════════════════════════════════════
# Videoconferencia
# ══════════════════════════════════════════════════════════════════

class SesionVirtualForm(forms.ModelForm):
    class Meta:
        model = SesionVirtual
        fields = ['tema', 'plataforma', 'titulo', 'url_reunion', 'fecha_hora', 'duracion_minutos']
        widgets = {
            'fecha_hora': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, curso=None, **kwargs):
        super().__init__(*args, **kwargs)
        if curso is not None:
            self.fields['tema'].queryset = Tema.objects.filter(curso=curso)
        self.fields['tema'].required = False
        self.fields['fecha_hora'].input_formats = ['%Y-%m-%dT%H:%M']
        _bootstrap(self.fields)