
# Create your views here.
from django.shortcuts import render, get_object_or_404, redirect
from .models import FichaVisual
from .forms import FichaVisualForm
from django.db import connection
from django.contrib.auth.decorators import login_required, user_passes_test

# Vista de inicio
def inicio(request):
    return render(request, 'inicio.html')

# Vista de login para admin
def login_admin(request):
    return render(request, 'login_admin.html')

# Vista de login para evaluador/docente
def login_evaluador(request):
    return render(request, 'login_evaluador.html')

# Vista para registrar un alumno
def registrar_alumno(request):
    if request.method == 'POST':
        form = FichaVisualForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_alumnos')
    else:
        form = FichaVisualForm()
    return render(request, 'registrar_alumno.html', {'form': form})

# Vista para listar todos los alumnos
def lista_alumnos(request):
    alumnos = FichaVisual.objects.all()
    return render(request, 'lista.html', {'alumnos': alumnos})

# Vista para buscar alumno por DNI y mostrar resultado
def resultado_consulta(request):
    if request.method == 'POST':
        dni = request.POST.get('dni')
        try:
            alumno = FichaVisual.objects.get(dni=dni)
            return render(request, 'resultado_consulta.html', {
                'existe': True,
                'alumno': alumno
            })
        except FichaVisual.DoesNotExist:
            return render(request, 'resultado_consulta.html', {
                'existe': False,
                'dni': dni
            })
    return redirect('panel_evaluador')

# Vista para actualizar datos permitidos
def actualizar_dato(request, dni):
    alumno = get_object_or_404(FichaVisual, dni=dni)
    if request.method == 'POST':
        # Solo actualizamos establecimiento, fue_oftalmologo y en_tratamiento
        alumno.establecimiento = request.POST.get('establecimiento', alumno.establecimiento)
        alumno.fue_oftalmologo = request.POST.get('fue_oftalmologo') == 'true'
        alumno.en_tratamiento = request.POST.get('en_tratamiento') == 'true'
        alumno.save()
        return redirect('resultado_consulta')
    return render(request, 'actualizar_dato.html', {'alumno': alumno})

# Vista para estadísticas usando la función mar() de PostgreSQL
def estadisticas(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM mar();")
        result = cursor.fetchone()
        stats = {
            'fueron': result[0],
            'no_fueron': result[1],
            'en_tratamiento': result[2],
            'no_tratamiento': result[3],
        }
    return render(request, 'estadistica.html', {'stats': stats})

# Función auxiliar para verificar si el usuario es admin
def es_admin(user):
    return user.is_superuser or user.groups.filter(name='Admin').exists()

# Función auxiliar para verificar si el usuario es evaluador/docente
def es_evaluador(user):
    return user.groups.filter(name='EvaluadorDocente').exists()

# Vista para el panel de admin
@login_required
@user_passes_test(es_admin)
def panel_admin(request):
    return render(request, 'panel_admin.html')

# Vista para el panel de evaluador/docente
@login_required
@user_passes_test(es_evaluador)
def panel_evaluador(request):
    return render(request, 'panel_evaluador.html')
