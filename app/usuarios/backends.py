from django.contrib.auth.backends import ModelBackend
from .models import UsuarioAutorizado


class ListaPermitidaBackend(ModelBackend):

    def authenticate(self, request, **kwargs):
        user = super().authenticate(request, **kwargs)

        if user is None:
            return None

        if user.is_superuser:
            return user

        if not UsuarioAutorizado.objects.filter(
            numero_usp=user.login,
            ativo=True
        ).exists():
            return None

        return user
