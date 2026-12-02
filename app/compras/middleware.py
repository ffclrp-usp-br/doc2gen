from django.contrib.auth import logout
from django.shortcuts import redirect
from django_oauth_usp.accounts.middleware import OAuthUspMiddleware
from usuarios.models import UsuarioAutorizado


class Doc2GenOAuthMiddleware(OAuthUspMiddleware):

    def __call__(self, request):
        if request.user.is_authenticated and request.user.is_superuser:
            return self.get_response(request)

        if request.user.is_authenticated:
            if not UsuarioAutorizado.objects.filter(
                numero_usp=request.user.login,
                ativo=True
            ).exists():
                logout(request)
                return redirect('login')

        return super().__call__(request)
