
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import (
    Libro, Categoria, Usuario, Alumno
)

User = get_user_model()


class LibroForm(forms.Form):

    codigo = forms.CharField(
        max_length=30,
        label='Código'
    )

    titulo = forms.CharField(
        max_length=150,
        label='Título'
    )

    autor = forms.CharField(
        max_length=100,
        label='Autor'
    )

    descripcion = forms.CharField(
        required=False,
        label='Descripción del libro',
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Escribe una breve descripción del libro...'
        })
    )

    editorial = forms.CharField(
        max_length=100,
        required=False
    )

    anio_publicacion = forms.IntegerField(
        required=False,
        min_value=1000,
        max_value=timezone.now().year,
        label='Año de publicación'
    )

    paginas = forms.IntegerField(
        required=False,
        min_value=1
    )

    empastado = forms.BooleanField(
        required=False,
        label='Empastado'
    )

    idioma = forms.CharField(
        max_length=30,
        initial='Español'
    )

    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.filter(
            fecha_eliminacion__isnull=True
        ),
        label='Categoría'
    )

    portada = forms.ImageField(
        required=False
    )

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.pop('instance', None)
        super().__init__(*args, **kwargs)

        if self.instance:

            campos = [
                'codigo',
                'titulo',
                'autor',
                'descripcion',
                'editorial',
                'anio_publicacion',
                'paginas',
                'empastado',
                'idioma'
            ]

            for campo in campos:
                self.fields[campo].initial = getattr(
                    self.instance,
                    campo
                )

            categoria = Categoria.objects.filter(
                relaciones_libro__libro=self.instance,
                relaciones_libro__fecha_eliminacion__isnull=True,
                fecha_eliminacion__isnull=True
            ).first()

            if categoria:
                self.fields['categoria'].initial = categoria

    def clean_codigo(self):
        codigo = self.cleaned_data['codigo']

        consulta = Libro.objects.filter(
            codigo=codigo
        )

        if self.instance:
            consulta = consulta.exclude(
                pk=self.instance.pk
            )

        if consulta.exists():
            raise ValidationError(
                'Ese código ya está registrado.'
            )

        return codigo


class CategoriaForm(forms.Form):

    categoria = forms.CharField(
        max_length=100,
        label='Nombre de categoría'
    )

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.pop('instance', None)
        super().__init__(*args, **kwargs)

        if self.instance:
            self.fields['categoria'].initial = (
                self.instance.categoria
            )

    def clean_categoria(self):
        nombre = self.cleaned_data['categoria']

        consulta = Categoria.objects.filter(
            categoria__iexact=nombre,
            fecha_eliminacion__isnull=True
        )

        if self.instance:
            consulta = consulta.exclude(
                pk=self.instance.pk
            )

        if consulta.exists():
            raise ValidationError(
                'Esa categoría ya existe.'
            )

        return nombre


class UsuarioDatosForm(forms.Form):

    clave_usuario = forms.CharField(
        max_length=30,
        label='Clave del alumno'
    )

    matricula = forms.CharField(
        max_length=20,
        label='Matrícula'
    )

    grado = forms.IntegerField(
        min_value=1,
        label='Grado'
    )

    grupo = forms.CharField(
        max_length=10,
        label='Grupo'
    )

    correo = forms.EmailField(
        required=False
    )

    nombre = forms.CharField(
        max_length=60
    )

    primer_apellido = forms.CharField(
        max_length=60
    )

    segundo_apellido = forms.CharField(
        max_length=60,
        required=False
    )

    direccion = forms.CharField(
        max_length=120
    )

    municipio = forms.CharField(
        max_length=60
    )

    entidad_federativa = forms.CharField(
        max_length=60
    )

    foto_perfil = forms.ImageField(
        required=False
    )

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.pop('instance', None)
        super().__init__(*args, **kwargs)

        if self.instance:

            campos = [
                'clave_usuario',
                'correo',
                'nombre',
                'primer_apellido',
                'segundo_apellido',
                'direccion',
                'municipio',
                'entidad_federativa'
            ]

            for campo in campos:
                self.fields[campo].initial = getattr(
                    self.instance,
                    campo
                )

            if self.instance.auth_user:
                try:
                    registro = Alumno.objects.get(
                        auth_user=self.instance.auth_user
                    )

                    self.fields['matricula'].initial = registro.matricula
                    self.fields['grado'].initial = registro.grado
                    self.fields['grupo'].initial = registro.grupo

                except Alumno.DoesNotExist:
                    pass

    def clean_clave_usuario(self):
        clave = self.cleaned_data['clave_usuario']

        consulta = Usuario.objects.filter(
            clave_usuario=clave
        )

        if self.instance:
            consulta = consulta.exclude(
                pk=self.instance.pk
            )

        if consulta.exists():
            raise ValidationError(
                'Esa clave ya está registrada.'
            )

        return clave

    def clean_matricula(self):
        matricula = self.cleaned_data['matricula']

        consulta = Alumno.objects.filter(
            matricula=matricula
        )

        if self.instance and self.instance.auth_user:
            consulta = consulta.exclude(
                auth_user=self.instance.auth_user
            )

        if consulta.exists():
            raise ValidationError(
                'Esa matrícula ya está registrada.'
            )

        return matricula

    def clean_foto_perfil(self):
        foto = self.cleaned_data.get('foto_perfil')

        if foto:

            if foto.size > 5 * 1024 * 1024:
                raise ValidationError(
                    'La imagen no debe superar los 5 MB.'
                )

            if foto.content_type not in [
                'image/jpeg',
                'image/png',
                'image/webp'
            ]:
                raise ValidationError(
                    'Usa una imagen JPG, PNG o WEBP.'
                )

        return foto


class UsuarioCrearForm(UsuarioDatosForm):

    password = forms.CharField(
        widget=forms.PasswordInput,
        label='Contraseña'
    )

    confirmar_password = forms.CharField(
        widget=forms.PasswordInput,
        label='Confirmar contraseña'
    )

    def clean(self):
        datos = super().clean()

        password = datos.get('password')
        confirmar = datos.get('confirmar_password')

        if password and confirmar and password != confirmar:
            self.add_error(
                'confirmar_password',
                'Las contraseñas no coinciden.'
            )

        if password:
            usuario_temporal = User(
                username=datos.get('clave_usuario', '')
            )

            try:
                validate_password(
                    password,
                    usuario_temporal
                )

            except ValidationError as error:
                self.add_error(
                    'password',
                    error
                )

        return datos


class UsuarioEditarForm(UsuarioDatosForm):
    pass
