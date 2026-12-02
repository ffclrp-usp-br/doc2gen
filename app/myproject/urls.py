"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a function:  from django.urls import path

    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. path('blog/', include('blog.urls')),
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from django.conf import settings
from django_oauth_usp.accounts.views import accounts_login, OAuthAuthorize


class Doc2GenOAuthAuthorize(OAuthAuthorize):
    def get_redirect_path(self, request):
        next_path = request.session.get('next')
        if next_path:
            return request.session.pop('next')
        return settings.LOGIN_REDIRECT_URL


doc2gen_authorize = Doc2GenOAuthAuthorize.as_view()

urlpatterns = [
    path('admin/', admin.site.urls),
    path('compras/', include('compras.urls')),
    path('auth/', include('django_oauth_usp.urls')),
    path('login', accounts_login, name='oauth_login'),
    path('authorize', doc2gen_authorize, name='authorize'),
    path('', RedirectView.as_view(pattern_name='compra_list', permanent=False)),
]