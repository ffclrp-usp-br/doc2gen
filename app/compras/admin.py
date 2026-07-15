from django.contrib import admin

from .models import Compra, Demanda, Item, Pesquisa, Empenho, ModeloDocumento, ArquivoConferencia


class ItemInline(admin.TabularInline):
    model = Item
    extra = 1
    readonly_fields = ('numero_ordem',)


class DemandaInline(admin.TabularInline):
    model = Demanda
    extra = 1


@admin.register(Compra)
class CompraAdmin(admin.ModelAdmin):
    list_display = ('numero_compra', 'numero_sei', 'modalidade', 'tipo', 'valor_total_previsto', 'nome_agente_contratacao')
    search_fields = ('numero_compra', 'numero_sei', 'objeto')
    inlines = [DemandaInline]


@admin.register(Demanda)
class DemandaAdmin(admin.ModelAdmin):
    list_display = ('numero_demanda', 'centro_gerencial', 'grupo_orcamentario', 'compra')
    list_filter = ('compra',)
    search_fields = ('numero_demanda', 'centro_gerencial')


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('demanda', 'numero_ordem', 'codigo_comprasgov', 'codigo_contabiliza', 'codigo_bem', 'descricao', 'item_despesa', 'unidade_medida', 'valor_medio')
    list_filter = ('demanda__compra',)
    search_fields = ('demanda__numero_demanda', 'descricao', 'codigo_comprasgov')


@admin.register(Pesquisa)
class PesquisaAdmin(admin.ModelAdmin):
    list_display = ('item', 'nome_fornecedor', 'valor_unitario')
    list_filter = ('item__demanda__compra',)
    search_fields = ('nome_fornecedor',)


@admin.register(Empenho)
class EmpenhoAdmin(admin.ModelAdmin):
    list_display = ('numero', 'data_empenho', 'organizacao', 'dotacao', 'contrato')
    list_filter = ('organizacao',)
    search_fields = ('numero', 'organizacao__nome')


@admin.register(ModeloDocumento)
class ModeloDocumentoAdmin(admin.ModelAdmin):
    list_display = ('modalidade', 'categoria', 'tipo', 'arquivo', 'data_atualizacao')
    list_filter = ('modalidade', 'categoria')
    search_fields = ('modalidade',)


@admin.register(ArquivoConferencia)
class ArquivoConferenciaAdmin(admin.ModelAdmin):
    list_display = ('modalidade', 'tipo_arquivo', 'descricao', 'arquivo', 'data_atualizacao')
    list_filter = ('modalidade', 'tipo_arquivo')
    search_fields = ('modalidade', 'descricao')
