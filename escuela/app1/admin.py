
# Register your models here.

from django.contrib import admin
from .models import FichaVisual

@admin.register(FichaVisual)
class FichaVisualAdmin(admin.ModelAdmin):
    # Campos que se mostrarán en la lista del admin
    list_display = (
        'alumno', 'dni', 'establecimiento', 'estado_ojos',
        'fue_oftalmologo', 'en_tratamiento', 'aprobado',
        'creado_por', 'fecha_creacion', 'modificado_por', 'fecha_modificacion'
    )

    # Campos por los que se puede buscar
    search_fields = ('alumno', 'dni', 'docente', 'evaluador')

    # Filtros laterales en el panel
    list_filter = ('estado_ojos', 'aprobado', 'fue_oftalmologo', 'en_tratamiento', 'sexo')

    # Orden por defecto
    ordering = ('alumno',)

    # Campos de solo lectura (para que no se editen manualmente)
    readonly_fields = ('fecha_creacion', 'fecha_modificacion', 'creado_por', 'modificado_por')

    # Asignar automáticamente el usuario logueado al crear/modificar
    def save_model(self, request, obj, form, change):
        if not change or not obj.creado_por:
            obj.creado_por = request.user
        else:
            obj.modificado_por = request.user
        super().save_model(request, obj, form, change)
