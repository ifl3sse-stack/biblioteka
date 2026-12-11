
from django.db import models
from django.conf import settings


class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)

    auth_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        db_column='id_auth_user',
        null=True,
        blank=True,
        related_name='perfil_biblioteca'
    )

    clave_usuario = models.CharField(max_length=30, unique=True)
    correo = models.EmailField(max_length=100, null=True, blank=True)
    nombre = models.CharField(max_length=60)
    primer_apellido = models.CharField(max_length=60)
    segundo_apellido = models.CharField(max_length=60, null=True, blank=True)
    direccion = models.CharField(max_length=120)
    municipio = models.CharField(max_length=60)
    entidad_federativa = models.CharField(max_length=60)
    estado = models.CharField(max_length=30, default='Activo')
    ultimo_inicio_sesion = models.DateTimeField(null=True, blank=True)
    fecha_alta = models.DateField(null=True, blank=True)
    fecha_edicion = models.DateField(null=True, blank=True)
    fecha_eliminacion = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'usuario'
        managed = False

    def __str__(self):
        return self.nombre + ' ' + self.primer_apellido


class Alumno(models.Model):
    id_alumno = models.AutoField(primary_key=True)

    nombre = models.CharField(max_length=100)
    matricula = models.CharField(max_length=20, unique=True)
    grado = models.IntegerField()
    grupo = models.CharField(max_length=10)
    correo = models.EmailField(max_length=100, null=True, blank=True)
    telefono = models.CharField(max_length=15, null=True, blank=True)

    auth_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        db_column='id_auth_user',
        null=True,
        blank=True,
        related_name='registro_escolar'
    )

    direccion = models.CharField(
        max_length=120,
        default='Pendiente'
    )

    municipio = models.CharField(
        max_length=60,
        default='Pendiente'
    )

    class Meta:
        db_table = 'alumno'
        managed = False

    def __str__(self):
        return self.nombre + ' - ' + self.matricula


class Categoria(models.Model):
    id_categoria = models.AutoField(primary_key=True)
    categoria = models.CharField(max_length=100)
    fecha_alta = models.DateField(null=True, blank=True)
    fecha_edicion = models.DateField(null=True, blank=True)
    fecha_eliminacion = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'categoria'
        managed = False

    def __str__(self):
        return self.categoria


class Libro(models.Model):
    id = models.AutoField(
        primary_key=True,
        db_column='id_ejemplar'
    )

    codigo = models.CharField(max_length=30, unique=True)
    titulo = models.CharField(max_length=150)
    autor = models.CharField(max_length=100)
    descripcion = models.TextField(null=True, blank=True)
    genero = models.CharField(max_length=50, null=True, blank=True)
    editorial = models.CharField(max_length=100, null=True, blank=True)
    anio_publicacion = models.PositiveSmallIntegerField(null=True, blank=True)
    paginas = models.IntegerField(null=True, blank=True)
    empastado = models.BooleanField(default=False, db_column='empastado')

    idioma = models.CharField(
        max_length=30,
        default='Español',
        null=True,
        blank=True
    )

    id_admin = models.IntegerField(null=True, blank=True)
    fecha_alta = models.DateField(null=True, blank=True)
    fecha_edicion = models.DateField(null=True, blank=True)
    fecha_eliminacion = models.DateField(null=True, blank=True)

    categorias = models.ManyToManyField(
        Categoria,
        through='CategoriaLibro',
        related_name='libros'
    )

    class Meta:
        db_table = 'ejemplar'
        managed = False

    def __str__(self):
        return self.titulo

    @property
    def portada(self):
        try:
            return PortadaLibro.objects.get(
                codigo=self.codigo
            ).imagen
        except PortadaLibro.DoesNotExist:
            return None


class CategoriaLibro(models.Model):
    id_categoria_libro = models.AutoField(primary_key=True)

    libro = models.ForeignKey(
        Libro,
        on_delete=models.DO_NOTHING,
        db_column='id_libro',
        related_name='relaciones_categoria'
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.DO_NOTHING,
        db_column='id_categoria',
        related_name='relaciones_libro'
    )

    fecha_alta = models.DateField(null=True, blank=True)
    fecha_edicion = models.DateField(null=True, blank=True)
    fecha_eliminacion = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'categoria_libro'
        managed = False

    def __str__(self):
        return self.libro.titulo + ' - ' + self.categoria.categoria


class PortadaLibro(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    imagen = models.ImageField(upload_to='portadas/')

    def __str__(self):
        return self.codigo


class PerfilAlumno(models.Model):
    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        db_column='id_usuario',
        related_name='perfil_foto'
    )

    foto = models.ImageField(
        upload_to='perfiles_alumnos/',
        blank=True,
        null=True
    )

    class Meta:
        db_table = 'libros_perfilalumno'

    def __str__(self):
        return 'Foto de ' + str(self.usuario)


class Prestamo(models.Model):
    id_prestamo = models.AutoField(primary_key=True)

    alumno = models.ForeignKey(
        Alumno,
        on_delete=models.DO_NOTHING,
        db_column='id_alumno',
        null=True,
        blank=True,
        related_name='prestamos'
    )

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.DO_NOTHING,
        db_column='id_usuario',
        null=True,
        blank=True,
        related_name='prestamos'
    )

    libro = models.ForeignKey(
        Libro,
        on_delete=models.DO_NOTHING,
        db_column='id_ejemplar',
        related_name='prestamos'
    )

    fecha_prestamo = models.DateField()
    fecha_limite = models.DateField()
    fecha_devolucion = models.DateField(null=True, blank=True)

    observaciones = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )

    fecha_alta = models.DateField(null=True, blank=True)
    fecha_edicion = models.DateField(null=True, blank=True)
    fecha_eliminacion = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'prestamo'
        managed = False

    def __str__(self):
        return self.libro.titulo
