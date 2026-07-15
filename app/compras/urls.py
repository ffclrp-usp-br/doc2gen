from . import views

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),
    
    path('', views.CompraListView.as_view(), name='compra_list'),
    path('nova/', views.CompraCreateView.as_view(), name='compra_create'),
    path('importar/compra/', views.CompraImportPDFView.as_view(), name='compra_import_pdf'),
    path('<int:pk>/editar/', views.CompraUpdateView.as_view(), name='compra_update'),
    path('<int:pk>/importar/demanda/', views.DemandaImportPDFView.as_view(), name='demanda_import_pdf'),
    path('<int:pk>/deletar/', views.CompraDeleteView.as_view(), name='compra_delete'),
    path('<int:compra_id>/itens/', views.ItemListView.as_view(), name='item_list'),
    path('<int:compra_id>/itens/novo/', views.ItemCreateView.as_view(), name='item_create'),
    path('item/<int:pk>/editar/', views.ItemUpdateView.as_view(), name='item_update'),
    path('item/<int:pk>/deletar/', views.ItemDeleteView.as_view(), name='item_delete'),
    path('<int:compra_id>/pesquisas/', views.PesquisaListView.as_view(), name='pesquisa_list'),
    path('pesquisa/<int:pk>/editar/', views.PesquisaUpdateView.as_view(), name='pesquisa_update'),
    path('pesquisa/<int:pk>/deletar/', views.PesquisaDeleteView.as_view(), name='pesquisa_delete'),
    path('<int:pk>/kit_conferencia/', views.KitConferenciaView.as_view(), name='kit_conferencia'),

    # Organizações
    path('organizacoes/', views.OrganizacaoListView.as_view(), name='organizacao_list'),
    path('organizacoes/nova/', views.OrganizacaoCreateView.as_view(), name='organizacao_create'),
    path('organizacoes/<int:pk>/editar/', views.OrganizacaoUpdateView.as_view(), name='organizacao_update'),
    path('organizacoes/<int:pk>/deletar/', views.OrganizacaoDeleteView.as_view(), name='organizacao_delete'),
    path('api/organizacao/buscar/', views.buscar_organizacao_cnpj, name='buscar_organizacao_cnpj'),
    path('api/organizacao/<int:org_id>/vinculos/', views.gerenciar_vinculos_ajax, name='gerenciar_vinculos_ajax'),
    path('api/compra/buscar/', views.buscar_compra_detalhes_ajax, name='buscar_compra_detalhes_ajax'),

    # Pessoas
    path('pessoas/', views.PessoaFisicaListView.as_view(), name='pessoa_list'),
    path('pessoas/nova/', views.PessoaFisicaCreateView.as_view(), name='pessoa_create'),
    path('pessoas/<int:pk>/editar/', views.PessoaFisicaUpdateView.as_view(), name='pessoa_update'),
    path('pessoas/<int:pk>/deletar/', views.PessoaFisicaDeleteView.as_view(), name='pessoa_delete'),

    # Contratos
    path('contratos/', views.ContratoListView.as_view(), name='contrato_list'),
    path('contratos/novo/', views.ContratoCreateView.as_view(), name='contrato_create'),
    path('contratos/<int:pk>/editar/', views.ContratoUpdateView.as_view(), name='contrato_update'),
    path('contratos/<int:pk>/deletar/', views.ContratoDeleteView.as_view(), name='contrato_delete'),
    path('contratos/<int:pk>/preencher/', views.ContratoPreencherView.as_view(), name='contrato_preencher'),
    path('contratos/<int:pk>/preencher/tci/', views.ContratoPreencherTermoCienciaView.as_view(), name='contrato_preencher_tci'),
    path('contratos/<int:pk>/empenho/upload/', views.ContratoEmpenhoUploadView.as_view(), name='contrato_empenho_upload'),
    path('contratos/empenho/upload/', views.ContratoEmpenhoUploadView.as_view(), name='contrato_empenho_upload_novo'),

    # Modelos Oficiais
    path('modelos-oficiais/', views.ModeloDocumentoListView.as_view(), name='modelodocumento_list'),
    path('modelos-oficiais/novo/', views.ModeloDocumentoCreateView.as_view(), name='modelodocumento_create'),
    path('modelos-oficiais/<int:pk>/editar/', views.ModeloDocumentoUpdateView.as_view(), name='modelodocumento_update'),
    path('modelos-oficiais/<int:pk>/deletar/', views.ModeloDocumentoDeleteView.as_view(), name='modelodocumento_delete'),

    # Arquivos de Conferência
    path('arquivos-conferencia/', views.ArquivoConferenciaListView.as_view(), name='arquivoconferencia_list'),
    path('arquivos-conferencia/novo/', views.ArquivoConferenciaCreateView.as_view(), name='arquivoconferencia_create'),
    path('arquivos-conferencia/<int:pk>/editar/', views.ArquivoConferenciaUpdateView.as_view(), name='arquivoconferencia_update'),
    path('arquivos-conferencia/<int:pk>/deletar/', views.ArquivoConferenciaDeleteView.as_view(), name='arquivoconferencia_delete'),
]
