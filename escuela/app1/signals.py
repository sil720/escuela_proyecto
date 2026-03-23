from django.db.models.signals import post_migrate
from django.contrib.auth.models import Group
from django.dispatch import receiver

@receiver(post_migrate)
def crear_grupos(sender, **kwargs):
    # Crear grupo Admin si no existe
    Group.objects.get_or_create(name='Admin')
    # Crear grupo EvaluadorDocente si no existe
    Group.objects.get_or_create(name='EvaluadorDocente')
