from django.urls import path
from . import views

urlpatterns = [
    # Inicio
    path('', views.inicio, name='inicio'),

    # Login diferenciado
    path('login/admin/', views.login_admin, name='login_admin'),
    path('login/evaluador/', views.login_evaluador, name='login_evaluador'),

    # Paneles
    path('panel/admin/', views.panel_admin, name='panel_admin'),
    path('panel/evaluador/', views.panel_evaluador, name='panel_evaluador'),

    # Registro y listado de alumnos
    path('alumnos/registrar/', views.registrar_alumno, name='registrar_alumno'),
    path('alumnos/', views.lista_alumnos, name='lista_alumnos'),

    # Consulta y detalle de alumno
    path('alumnos/consulta/', views.resultado_consulta, name='resultado_consulta'),
    path('alumnos/<str:dni>/', views.detalle_alumno, name='detalle_alumno'),

    # Actualización de datos permitidos
    path('alumnos/<str:dni>/actualizar/', views.actualizar_dato, name='actualizar_dato'),

    # Estadísticas
    path('estadisticas/', views.estadisticas, name='estadisticas'),
]
