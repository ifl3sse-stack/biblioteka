
from django.urls import path
from . import views

urlpatterns = [
    path('ejemplares/', views.lista_libros, name='lista_libros'),

    path('registrar/', views.registrar_libro, name='registrar_libro'),
    path('editar-libro/<int:pk>/', views.editar_libro, name='editar_libro'),
    path('eliminar-libro/<int:pk>/', views.eliminar_libro, name='eliminar_libro'),
    path('editar-campo/<int:pk>/', views.editar_campo_libro, name='editar_campo_libro'),

    path('categorias/', views.lista_categorias, name='lista_categorias'),
    path('categorias/registrar/', views.registrar_categoria, name='registrar_categoria'),
    path('categorias/editar/<int:pk>/', views.editar_categoria, name='editar_categoria'),
    path('categorias/eliminar/<int:pk>/', views.eliminar_categoria, name='eliminar_categoria'),

    path('usuarios/', views.lista_usuarios, name='lista_usuarios'),
    path('usuarios/registrar/', views.registrar_usuario, name='registrar_usuario'),
    path('usuarios/editar/<int:pk>/', views.editar_usuario, name='editar_usuario'),
    path('usuarios/eliminar/<int:pk>/', views.eliminar_usuario, name='eliminar_usuario'),

    path('agregar-portada/<str:codigo>/', views.agregar_portada, name='agregar_portada'),
    path('subir-logo/', views.subir_logo, name='subir_logo'),

    path('prestamos/', views.lista_prestamos, name='lista_prestamos'),
    path('prestamos/agregar/', views.agregar_prestamo, name='agregar_prestamo'),
    path('devolver-prestamo/<int:pk>/', views.devolver_prestamo, name='devolver_prestamo'),
]
