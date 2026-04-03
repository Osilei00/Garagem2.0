from django.contrib import admin
from .models import Categoria, Marca, Produto, ImagemProduto


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'marca', 'cor', 'preco', 'quantidade_estoque', 'is_active')
    list_filter = ('categoria', 'marca', 'is_active')
    search_fields = ('nome', 'descricao', 'marca__nome')
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome', 'descricao', 'categoria', 'marca')
        }),
        ('Detalhes do Modelo', {
            'fields': ('ano', 'cor')
        }),
        ('Preço e Estoque', {
            'fields': ('preco', 'quantidade_estoque', 'is_active')
        }),
    )


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'descricao', 'created_at')
    search_fields = ('nome',)


@admin.register(Marca)
class MarcaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'pais', 'created_at')
    search_fields = ('nome', 'pais')


@admin.register(ImagemProduto)
class ImagemProdutoAdmin(admin.ModelAdmin):
    list_display = ('produto', 'imagem', 'created_at')
    search_fields = ('produto__nome',)
    raw_id_fields = ('produto',)