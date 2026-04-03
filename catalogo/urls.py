from django.urls import path
from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('produtos/', views.ProdutoListView.as_view(), name='produtos'),
    path('produto/<int:produto_id>/', views.ProdutoDetailView.as_view(), name='produto_detalhe'),
    path('galeria/', views.GaleriaEstoqueView.as_view(), name='galeria_estoque'),
    path('upload-lote/', views.UploadLoteView.as_view(), name='upload_lote'),
    path('upload-zip/', views.UploadZipView.as_view(), name='upload_zip'),
    path('produto/<int:produto_id>/reservar/', views.ReservarProdutoView.as_view(), name='reservar_produto'),
    path('produto/<int:produto_id>/editar-nome/', views.EditarNomeProdutoView.as_view(), name='editar_nome_produto'),
    path('produto/<int:produto_id>/excluir/', views.ExcluirProdutoView.as_view(), name='excluir_produto'),
    path('excluir-lote/', views.ExcluirLoteView.as_view(), name='excluir_lote'),
]