
# Create your models here.

from django.db import models
from django.core.validators import RegexValidator

class FichaVisual(models.Model):
    establecimiento = models.CharField(max_length=200)
    alumno_nombre = models.CharField(max_length=100)
    alumno_apellido = models.CharField(max_length=100)
    turno = models.CharField(max_length=50, blank=True, null=True)
    docente_nombre = models.CharField(max_length=100, blank=True, null=True)
    docente_apellido = models.CharField(max_length=100, blank=True, null=True)
    sexo = models.CharField(
        max_length=1,
        choices=[('F', 'Femenino'), ('M', 'Masculino')]
    )
    dni = models.CharField(
        max_length=20,
        unique=True,
        validators=[RegexValidator(r'^\d+$', 'El DNI debe contener solo números')]
    )
    sala = models.CharField(max_length=100, blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    fecha = models.DateField(blank=True, null=True)
    obra_social = models.CharField(max_length=200, blank=True, null=True)
    evaluador = models.CharField(max_length=200, blank=True, null=True)
    od_lejos = models.CharField(max_length=50, blank=True, null=True)
    oi_lejos = models.CharField(max_length=50, blank=True, null=True)
    ambos_cerca = models.CharField(max_length=50, blank=True, null=True)
    estado_ojos = models.CharField(
        max_length=20,
        choices=[('Alterada', 'Alterada'), ('Dudosa', 'Dudosa'), ('Conservada', 'Conservada')]
    )
    apreciacion = models.CharField(
        max_length=20,
        choices=[('GRADO I', 'GRADO I'), ('GRADO II', 'GRADO II'), ('GRADO III', 'GRADO III')]
    )
    autoriza = models.BooleanField(default=False)
    observaciones = models.TextField(blank=True, null=True)
    aprobado = models.BooleanField(default=False)  # Solo admin puede cambiar a TRUE
    fue_oftalmologo = models.BooleanField(default=False)
    en_tratamiento = models.BooleanField(default=False)

    # Auditoría (texto y timestamps, como en el SQL)
    creado_por = models.CharField(max_length=200, blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    modificado_por = models.CharField(max_length=200, blank=True, null=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.alumno_nombre} {self.alumno_apellido} - DNI {self.dni}"

    def save(self, *args, **kwargs):
        # Normalizar DNI: reemplazar caracteres no numéricos por '0'
        if self.dni:
            self.dni = ''.join([c if c.isdigit() else '0' for c in self.dni])
        super().save(*args, **kwargs)
