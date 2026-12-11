
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.files.storage import default_storage
from django.db import transaction, IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import (
    Libro, Categoria, Usuario, Alumno, CategoriaLibro,
    PortadaLibro, PerfilAlumno, Prestamo
)

from .forms import (
    LibroForm, CategoriaForm,
    UsuarioCrearForm, UsuarioEditarForm
)

User = get_user_model()


def es_administrador(user):
    return user.is_authenticated and (
        user.is_staff or user.is_superuser
    )


administrador_requerido = user_passes_test(
    es_administrador,
    login_url='/login/'
)


def esta_disponible(libro):
    return not Prestamo.objects.filter(
        libro=libro,
        fecha_devolucion__isnull=True,
        fecha_eliminacion__isnull=True
    ).exists()


@login_required
def lista_libros(request):
    if not es_administrador(request.user):
        return redirect('login')

    libros = Libro.objects.filter(
        fecha_eliminacion__isnull=True
    ).order_by('titulo')

    for libro in libros:
        libro.disponible = esta_disponible(libro)

        libro.categoria_actual = Categoria.objects.filter(
            relaciones_libro__libro=libro,
            relaciones_libro__fecha_eliminacion__isnull=True,
            fecha_eliminacion__isnull=True
        ).first()

    # El logo usa el mismo almacenamiento de medios que las portadas.
    # En Vercel, default_storage apunta a Cloudinary; en desarrollo local,
    # apunta a la carpeta MEDIA_ROOT.
    logo = None
    extensiones_logo = ('.jpg', '.jpeg', '.png', '.webp')

    if getattr(settings, 'CLOUDINARY_CONFIGURED', False):
        # El comando migrar_logo_cloudinary.py sube este public_id estable.
        logo = default_storage.url(
            'logo_biblioteca/logo_biblioteca.jpg'
        )
    else:
        for extension in extensiones_logo:
            nombre_logo = f'logo_biblioteca/logo_biblioteca{extension}'
            if default_storage.exists(nombre_logo):
                logo = default_storage.url(nombre_logo)
                break

    return render(request, 'libros/libro_list.html', {
        'libros': libros,
        'logo': logo
    })


@login_required
@administrador_requerido
def registrar_libro(request):
    if request.method == 'POST':
        formulario = LibroForm(request.POST, request.FILES)

        if formulario.is_valid():
            datos = formulario.cleaned_data
            hoy = timezone.localdate()

            libro = Libro.objects.create(
                codigo=datos['codigo'],
                titulo=datos['titulo'],
                autor=datos['autor'],
                descripcion=datos.get('descripcion') or None,
                editorial=datos.get('editorial'),
                anio_publicacion=datos.get('anio_publicacion'),
                paginas=datos.get('paginas'),
                empastado=datos.get('empastado', False),
                idioma=datos.get('idioma') or 'Español',
                fecha_alta=hoy
            )

            CategoriaLibro.objects.create(
                libro=libro,
                categoria=datos['categoria'],
                fecha_alta=hoy
            )

            portada = datos.get('portada')

            if portada:
                PortadaLibro.objects.update_or_create(
                    codigo=libro.codigo,
                    defaults={'imagen': portada}
                )

            messages.success(request, 'Libro registrado correctamente.')
            return redirect('lista_libros')

    else:
        formulario = LibroForm()

    return render(request, 'libros/registrar_libro.html', {
        'formulario': formulario,
        'editar': False
    })


@login_required
@administrador_requerido
def editar_libro(request, pk):
    libro = get_object_or_404(
        Libro,
        pk=pk,
        fecha_eliminacion__isnull=True
    )

    if request.method == 'POST':
        formulario = LibroForm(
            request.POST,
            request.FILES,
            instance=libro
        )

        if formulario.is_valid():
            datos = formulario.cleaned_data
            hoy = timezone.localdate()

            libro.codigo = datos['codigo']
            libro.titulo = datos['titulo']
            libro.autor = datos['autor']
            libro.descripcion = datos.get('descripcion') or None
            libro.editorial = datos.get('editorial')
            libro.anio_publicacion = datos.get('anio_publicacion')
            libro.paginas = datos.get('paginas')
            libro.empastado = datos.get('empastado', False)
            libro.idioma = datos.get('idioma') or 'Español'
            libro.fecha_edicion = hoy
            libro.save()

            CategoriaLibro.objects.filter(
                libro=libro,
                fecha_eliminacion__isnull=True
            ).update(
                fecha_eliminacion=hoy,
                fecha_edicion=hoy
            )

            CategoriaLibro.objects.create(
                libro=libro,
                categoria=datos['categoria'],
                fecha_alta=hoy
            )

            portada = datos.get('portada')

            if portada:
                PortadaLibro.objects.update_or_create(
                    codigo=libro.codigo,
                    defaults={'imagen': portada}
                )

            messages.success(request, 'Libro actualizado correctamente.')
            return redirect('lista_libros')

    else:
        formulario = LibroForm(instance=libro)

    return render(request, 'libros/registrar_libro.html', {
        'formulario': formulario,
        'editar': True,
        'libro': libro
    })


@login_required
@administrador_requerido
def eliminar_libro(request, pk):
    if request.method == 'POST':
        libro = get_object_or_404(Libro, pk=pk)

        hoy = timezone.localdate()
        libro.fecha_eliminacion = hoy
        libro.fecha_edicion = hoy
        libro.save()

        messages.success(request, 'Libro eliminado del catálogo.')

    return redirect('lista_libros')


@login_required
@administrador_requerido
def editar_campo_libro(request, pk):
    libro = get_object_or_404(Libro, pk=pk)

    if request.method == 'POST':
        campo = request.POST.get('campo')
        valor = request.POST.get('valor')

        campos_permitidos = [
            'codigo', 'titulo', 'autor', 'descripcion', 'genero',
            'editorial', 'anio_publicacion',
            'paginas', 'idioma', 'empastado'
        ]

        if campo in campos_permitidos:
            if campo == 'empastado':
                libro.empastado = valor in ('1', 'true', 'on', 'si', 'sí')
            else:
                setattr(libro, campo, valor or None)
            libro.fecha_edicion = timezone.localdate()
            libro.save()

            messages.success(request, 'Dato actualizado.')

    return redirect('lista_libros')


@login_required
@administrador_requerido
def lista_categorias(request):
    categorias = Categoria.objects.filter(
        fecha_eliminacion__isnull=True
    ).order_by('categoria')

    return render(request, 'libros/categorias.html', {
        'categorias': categorias
    })


@login_required
@administrador_requerido
def registrar_categoria(request):
    if request.method == 'POST':
        formulario = CategoriaForm(request.POST)

        if formulario.is_valid():
            Categoria.objects.create(
                categoria=formulario.cleaned_data['categoria'],
                fecha_alta=timezone.localdate()
            )

            messages.success(request, 'Categoría agregada.')
            return redirect('lista_categorias')

    else:
        formulario = CategoriaForm()

    return render(request, 'libros/categorias_form.html', {
        'formulario': formulario,
        'editar': False
    })


@login_required
@administrador_requerido
def editar_categoria(request, pk):
    categoria = get_object_or_404(
        Categoria,
        pk=pk,
        fecha_eliminacion__isnull=True
    )

    if request.method == 'POST':
        formulario = CategoriaForm(
            request.POST,
            instance=categoria
        )

        if formulario.is_valid():
            categoria.categoria = formulario.cleaned_data['categoria']
            categoria.fecha_edicion = timezone.localdate()
            categoria.save()

            messages.success(request, 'Categoría actualizada.')
            return redirect('lista_categorias')

    else:
        formulario = CategoriaForm(instance=categoria)

    return render(request, 'libros/categorias_form.html', {
        'formulario': formulario,
        'editar': True,
        'categoria': categoria
    })


@login_required
@administrador_requerido
def eliminar_categoria(request, pk):
    if request.method == 'POST':
        categoria = get_object_or_404(Categoria, pk=pk)

        hoy = timezone.localdate()
        categoria.fecha_eliminacion = hoy
        categoria.fecha_edicion = hoy
        categoria.save()

        messages.success(request, 'Categoría eliminada.')

    return redirect('lista_categorias')


@login_required
@administrador_requerido
def lista_usuarios(request):
    alumnos = Usuario.objects.filter(
        fecha_eliminacion__isnull=True
    ).order_by('nombre', 'primer_apellido')

    fotos = {}

    for perfil in PerfilAlumno.objects.filter(usuario__in=alumnos):
        fotos[perfil.usuario_id] = perfil.foto

    for alumno in alumnos:
        alumno.foto_actual = fotos.get(alumno.pk)

        alumno.registro_escolar = Alumno.objects.filter(
            auth_user=alumno.auth_user
        ).first() if alumno.auth_user else None

    return render(request, 'libros/usuarios.html', {
        'alumnos': alumnos,
        'usuarios': alumnos
    })


@login_required
@administrador_requerido
def registrar_usuario(request):
    if request.method == 'POST':
        formulario = UsuarioCrearForm(
            request.POST,
            request.FILES
        )

        if formulario.is_valid():
            datos = formulario.cleaned_data
            hoy = timezone.localdate()

            with transaction.atomic():
                cuenta = User.objects.create_user(
                    username=datos['clave_usuario'],
                    email=datos.get('correo') or '',
                    password=datos['password']
                )

                alumno_usuario = Usuario.objects.create(
                    auth_user=cuenta,
                    clave_usuario=datos['clave_usuario'],
                    correo=datos.get('correo'),
                    nombre=datos['nombre'],
                    primer_apellido=datos['primer_apellido'],
                    segundo_apellido=datos.get('segundo_apellido'),
                    direccion=datos['direccion'],
                    municipio=datos['municipio'],
                    entidad_federativa=datos['entidad_federativa'],
                    estado='Activo',
                    fecha_alta=hoy
                )

                Alumno.objects.create(
                    auth_user=cuenta,
                    nombre=datos['nombre'],
                    matricula=datos['matricula'],
                    grado=datos['grado'],
                    grupo=datos['grupo'],
                    correo=datos.get('correo'),
                    direccion=datos['direccion'],
                    municipio=datos['municipio']
                )

                foto = datos.get('foto_perfil')

                if foto:
                    PerfilAlumno.objects.create(
                        usuario=alumno_usuario,
                        foto=foto
                    )

            messages.success(request, 'Alumno registrado correctamente.')
            return redirect('lista_usuarios')

    else:
        formulario = UsuarioCrearForm()

    return render(request, 'libros/usuario_form.html', {
        'formulario': formulario,
        'editar': False
    })


@login_required
@administrador_requerido
def editar_usuario(request, pk):
    alumno_usuario = get_object_or_404(
        Usuario,
        pk=pk,
        fecha_eliminacion__isnull=True
    )

    if request.method == 'POST':
        formulario = UsuarioEditarForm(
            request.POST,
            request.FILES,
            instance=alumno_usuario
        )

        if formulario.is_valid():
            datos = formulario.cleaned_data
            hoy = timezone.localdate()

            alumno_usuario.clave_usuario = datos['clave_usuario']
            alumno_usuario.correo = datos.get('correo')
            alumno_usuario.nombre = datos['nombre']
            alumno_usuario.primer_apellido = datos['primer_apellido']
            alumno_usuario.segundo_apellido = datos.get('segundo_apellido')
            alumno_usuario.direccion = datos['direccion']
            alumno_usuario.municipio = datos['municipio']
            alumno_usuario.entidad_federativa = datos['entidad_federativa']
            alumno_usuario.fecha_edicion = hoy
            alumno_usuario.save()

            if alumno_usuario.auth_user:
                alumno_usuario.auth_user.username = alumno_usuario.clave_usuario
                alumno_usuario.auth_user.email = alumno_usuario.correo or ''
                alumno_usuario.auth_user.save()

                Alumno.objects.update_or_create(
                    auth_user=alumno_usuario.auth_user,
                    defaults={
                        'nombre': datos['nombre'],
                        'matricula': datos['matricula'],
                        'grado': datos['grado'],
                        'grupo': datos['grupo'],
                        'correo': datos.get('correo'),
                        'direccion': datos['direccion'],
                        'municipio': datos['municipio']
                    }
                )

            foto = datos.get('foto_perfil')

            if foto:
                PerfilAlumno.objects.update_or_create(
                    usuario=alumno_usuario,
                    defaults={'foto': foto}
                )

            messages.success(request, 'Datos del alumno actualizados.')
            return redirect('lista_usuarios')

    else:
        formulario = UsuarioEditarForm(instance=alumno_usuario)

    foto_actual = None

    try:
        foto_actual = alumno_usuario.perfil_foto.foto
    except PerfilAlumno.DoesNotExist:
        pass

    return render(request, 'libros/usuario_form.html', {
        'formulario': formulario,
        'editar': True,
        'alumno': alumno_usuario,
        'foto_actual': foto_actual
    })


@login_required
@administrador_requerido
def eliminar_usuario(request, pk):
    if request.method == 'POST':
        alumno = get_object_or_404(Usuario, pk=pk)

        hoy = timezone.localdate()

        alumno.estado = 'Inactivo'
        alumno.fecha_eliminacion = hoy
        alumno.fecha_edicion = hoy
        alumno.save()

        if alumno.auth_user:
            alumno.auth_user.is_active = False
            alumno.auth_user.save()

        messages.success(request, 'Alumno desactivado.')

    return redirect('lista_usuarios')


# AGREGAR O ACTUALIZAR PORTADA
@login_required
@administrador_requerido
def agregar_portada(request, codigo):
    libro = get_object_or_404(Libro, codigo=codigo)

    if request.method == 'POST':
        imagen = (
            request.FILES.get('imagen')
            or request.FILES.get('portada')
        )

        if imagen:
            PortadaLibro.objects.update_or_create(
                codigo=libro.codigo,
                defaults={'imagen': imagen}
            )

            libro.fecha_edicion = timezone.localdate()
            libro.save()

            messages.success(
                request,
                'Portada guardada correctamente.'
            )
        else:
            messages.error(
                request,
                'No se recibió ninguna imagen.'
            )

    return redirect('lista_libros')


@login_required
@administrador_requerido
def subir_logo(request):
    if request.method == 'POST':
        logo = request.FILES.get('logo')

        if not logo:
            messages.error(request, 'No se recibió ninguna imagen.')
            return redirect('lista_libros')

        extension = Path(logo.name).suffix.lower()
        extensiones_permitidas = {'.jpg', '.jpeg', '.png', '.webp'}
        if extension not in extensiones_permitidas:
            messages.error(
                request,
                'El logo debe ser JPG, JPEG, PNG o WEBP.'
            )
            return redirect('lista_libros')

        if getattr(settings, 'CLOUDINARY_CONFIGURED', False):
            # Usamos un public_id fijo para reemplazar el logo anterior
            # y que el encabezado siempre pueda encontrarlo.
            import cloudinary.uploader

            cloudinary.uploader.upload(
                logo,
                public_id='media/logo_biblioteca/logo_biblioteca',
                resource_type='image',
                overwrite=True,
                invalidate=True,
                tags=['media', 'logo-biblioteca'],
            )
        else:
            # En desarrollo local se guarda en MEDIA_ROOT.
            nombre_archivo = (
                f'logo_biblioteca/logo_biblioteca{extension}'
            )

            try:
                _, archivos = default_storage.listdir('logo_biblioteca')
            except FileNotFoundError:
                archivos = []

            for archivo in archivos:
                default_storage.delete(
                    f'logo_biblioteca/{archivo}'
                )

            default_storage.save(nombre_archivo, logo)

        messages.success(request, 'Logo actualizado.')

    return redirect('lista_libros')


# ---------------------------------------
# REGISTRAR PRÉSTAMO DESDE ADMINISTRACIÓN
# ---------------------------------------

@login_required
@administrador_requerido
def agregar_prestamo(request):
    alumnos = Alumno.objects.all().order_by('nombre')

    libros = Libro.objects.filter(
        fecha_eliminacion__isnull=True
    ).order_by('titulo')

    if request.method == 'POST':
        alumno_id = request.POST.get('alumno')
        libro_id = request.POST.get('libro')
        observaciones = request.POST.get('observaciones', '').strip()

        if not alumno_id or not libro_id:
            messages.error(request, 'Selecciona un alumno y un libro.')

            return render(request, 'libros/agregar_prestamo.html', {
                'alumnos': alumnos,
                'libros': libros
            })

        try:
            with transaction.atomic():

                alumno = get_object_or_404(
                    Alumno.objects.select_for_update(),
                    pk=alumno_id
                )

                libro = get_object_or_404(
                    Libro.objects.select_for_update(),
                    pk=libro_id,
                    fecha_eliminacion__isnull=True
                )

                prestamos_activos = Prestamo.objects.filter(
                    alumno=alumno,
                    fecha_devolucion__isnull=True,
                    fecha_eliminacion__isnull=True
                ).count()

                if prestamos_activos >= 3:
                    messages.error(
                        request,
                        'Este alumno ya tiene 3 préstamos activos.'
                    )

                    return render(request, 'libros/agregar_prestamo.html', {
                        'alumnos': alumnos,
                        'libros': libros
                    })

                if not esta_disponible(libro):
                    messages.error(
                        request,
                        'Este libro ya está prestado.'
                    )

                    return render(request, 'libros/agregar_prestamo.html', {
                        'alumnos': alumnos,
                        'libros': libros
                    })

                hoy = timezone.localdate()

                usuario_relacionado = None

                if alumno.auth_user:
                    usuario_relacionado = Usuario.objects.filter(
                        auth_user=alumno.auth_user
                    ).first()

                Prestamo.objects.create(
                    alumno=alumno,
                    usuario=usuario_relacionado,
                    libro=libro,
                    fecha_prestamo=hoy,
                    fecha_limite=hoy + timedelta(days=18),
                    observaciones=observaciones or None,
                    fecha_alta=hoy
                )

            messages.success(
                request,
                'Préstamo registrado correctamente. La fecha límite es dentro de 18 días.'
            )

            return redirect('lista_prestamos')

        except IntegrityError:
            messages.error(
                request,
                'No se pudo registrar el préstamo. Comprueba que el libro siga disponible.'
            )

    return render(request, 'libros/agregar_prestamo.html', {
        'alumnos': alumnos,
        'libros': libros
    })


@login_required
@administrador_requerido
def lista_prestamos(request):
    prestamos = Prestamo.objects.filter(
        fecha_eliminacion__isnull=True
    ).select_related(
        'libro',
        'alumno',
        'usuario'
    ).order_by('-fecha_prestamo')

    return render(request, 'libros/prestamos.html', {
        'prestamos': prestamos
    })


@login_required
@administrador_requerido
def devolver_prestamo(request, pk):
    if request.method == 'POST':
        prestamo = get_object_or_404(
            Prestamo,
            pk=pk
        )

        if prestamo.fecha_devolucion is None:
            hoy = timezone.localdate()

            prestamo.fecha_devolucion = hoy
            prestamo.fecha_edicion = hoy
            prestamo.save()

            messages.success(
                request,
                'Libro marcado como devuelto. Ya está disponible nuevamente.'
            )

    return redirect('lista_prestamos')
