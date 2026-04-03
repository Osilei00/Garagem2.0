from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.http import JsonResponse
from datetime import datetime
from decimal import Decimal
from .models import Produto, ImagemProduto, Categoria, Marca
from accounts.models import Cargo
import zipfile
import io
import os
import re
import logging

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_FILE = os.path.join(BASE_DIR, 'log.txt')


def registrar_log(acao, usuario, detalhes):
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            data_hora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            linha = f"[{data_hora}] [{acao}] Usuário: {usuario} | {detalhes}\n"
            f.write(linha)
    except Exception as e:
        logger.error(f"Erro ao registrar log: {e}")


def filtrar_imagens_por_permissao(request, queryset):
    if request.user.cargo == Cargo.STAFF or request.user.cargo == Cargo.VENDEDOR_NIVEL_1:
        return queryset
    elif request.user.cargo == Cargo.VENDEDOR_NIVEL_2:
        clientes_ids = request.user.clientes_cadastrados.filter(
            cargo=Cargo.CLIENTE_NIVEL_2
        ).values_list('id', flat=True)
        return queryset.filter(usuario_id__in=clientes_ids) | queryset.filter(usuario=request.user)
    elif request.user.cargo in [Cargo.CLIENTE_NIVEL_1, Cargo.CLIENTE_NIVEL_2]:
        return queryset.filter(usuario=request.user) | queryset.filter(produto__cliente_reservado=request.user)
    return queryset


def extrair_nome_produto(nome_arquivo):
    nome_sem_ext = os.path.splitext(nome_arquivo)[0]
    nome_sem_ext = re.sub(r'[-_]', ' ', nome_sem_ext)
    nome_sem_ext = nome_sem_ext.title()
    return nome_sem_ext


def filtrar_produtos_por_permissao(request, queryset):
    if request.user.cargo == Cargo.STAFF or request.user.cargo == Cargo.VENDEDOR_NIVEL_1:
        return queryset
    elif request.user.cargo == Cargo.VENDEDOR_NIVEL_2:
        clientes_ids = request.user.clientes_cadastrados.filter(
            cargo=Cargo.CLIENTE_NIVEL_2
        ).values_list('id', flat=True)
        return queryset.filter(imagem__usuario_id__in=clientes_ids) | queryset.filter(imagem__usuario=request.user)
    elif request.user.cargo in [Cargo.CLIENTE_NIVEL_1, Cargo.CLIENTE_NIVEL_2]:
        return queryset.filter(imagem__usuario=request.user) | queryset.filter(cliente_reservado=request.user)
    return queryset


class HomeView(View):
    template_name = 'home.html'

    def get(self, request):
        produtos = Produto.objects.filter(is_active=True)
        if request.user.is_authenticated:
            produtos = filtrar_produtos_por_permissao(request, produtos)
        produtos = produtos[:12]
        categorias = Categoria.objects.all()[:6]
        return render(request, self.template_name, {
            'produtos': produtos,
            'categorias': categorias
        })


class ProdutoListView(View):
    template_name = 'produtos.html'

    def get(self, request):
        produtos_list = Produto.objects.filter(is_active=True)
        if request.user.is_authenticated:
            produtos_list = filtrar_produtos_por_permissao(request, produtos_list)
        
        categoria_id = request.GET.get('categoria')
        marca_id = request.GET.get('marca')
        busca = request.GET.get('q')
        
        if categoria_id:
            produtos_list = produtos_list.filter(categoria_id=categoria_id)
        if marca_id:
            produtos_list = produtos_list.filter(marca_id=marca_id)
        if busca:
            produtos_list = produtos_list.filter(nome__icontains=busca)
        
        paginator = Paginator(produtos_list, 12)
        page_number = request.GET.get('page')
        produtos = paginator.get_page(page_number)
        
        categorias = Categoria.objects.all()
        marcas = Marca.objects.all()
        
        return render(request, self.template_name, {
            'produtos': produtos,
            'categorias': categorias,
            'marcas': marcas,
        })


class ProdutoDetailView(View):
    template_name = 'produto_detalhe.html'

    def get(self, request, produto_id):
        produto = get_object_or_404(Produto, id=produto_id, is_active=True)
        try:
            imagem = produto.imagem
        except ImagemProduto.DoesNotExist:
            imagem = None
        produtos_relacionados = Produto.objects.filter(
            categoria=produto.categoria, 
            is_active=True
        ).exclude(id=produto.id)[:4]
        
        return render(request, self.template_name, {
            'produto': produto,
            'imagem': imagem,
            'produtos_relacionados': produtos_relacionados
        })


class GaleriaEstoqueView(View):
    template_name = 'galeria_estoque.html'

    def get(self, request):
        imagens_list = ImagemProduto.objects.select_related('produto', 'produto__reservado_por', 'usuario').all()
        imagens_list = filtrar_imagens_por_permissao(request, imagens_list)
        
        busca = request.GET.get('q')
        usuario_id = request.GET.get('usuario')
        
        if busca:
            imagens_list = imagens_list.filter(produto__nome__icontains=busca)
        if usuario_id:
            imagens_list = imagens_list.filter(usuario_id=usuario_id)
        
        paginator = Paginator(imagens_list, 24)
        page_number = request.GET.get('page')
        imagens = paginator.get_page(page_number)
        
        from accounts.models import Usuario, Cargo
        
        total_estoque = filtrar_imagens_por_permissao(request, ImagemProduto.objects.all()).count()
        
        usuarios = []
        
        if request.user.cargo == Cargo.STAFF or request.user.cargo == Cargo.VENDEDOR_NIVEL_1:
            usuarios = Usuario.objects.all()
        elif request.user.cargo == Cargo.VENDEDOR_NIVEL_2:
            usuarios = Usuario.objects.filter(
                cadastrado_por=request.user,
                cargo__in=[Cargo.CLIENTE_NIVEL_1, Cargo.CLIENTE_NIVEL_2]
            )
        elif request.user.cargo in [Cargo.CLIENTE_NIVEL_1, Cargo.CLIENTE_NIVEL_2]:
            usuarios = Usuario.objects.filter(id=request.user.id)
        else:
            usuarios = Usuario.objects.filter(id=request.user.id)
        
        ultima_reserva = Produto.objects.filter(
            reservado_por=request.user
        ).order_by('-updated_at').first()
        
        ultimo_nome_cliente = ultima_reserva.nome_reserva if ultima_reserva else ''
        ultima_data_album = ultima_reserva.nome_album if ultima_reserva else None
        
        return render(request, self.template_name, {
            'imagens': imagens,
            'usuarios': usuarios,
            'total_estoque': total_estoque,
            'ultimo_nome_cliente': ultimo_nome_cliente,
            'ultima_data_album': ultima_data_album,
        })


@method_decorator(csrf_exempt, name='dispatch')
class UploadLoteView(LoginRequiredMixin, View):
    template_name = 'upload_lote.html'
    login_url = '/login/'

    def get(self, request):
        if request.user.cargo == 'cliente_nivel_2':
            messages.error(request, 'Você não tem permissão para fazer upload de imagens.')
            return redirect('home')
        return render(request, self.template_name)

    def post(self, request):
        if request.user.cargo == 'cliente_nivel_2':
            messages.error(request, 'Você não tem permissão para fazer upload de imagens.')
            return redirect('home')
        
        arquivos = request.FILES.getlist('imagens')

        if not arquivos:
            messages.error(request, 'Selecione pelo menos uma imagem.')
            return redirect('upload_lote')

        produtos_criados = 0
        erros = []

        for arquivo in arquivos:
            if arquivo.name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                nome_produto = extrair_nome_produto(arquivo.name)
                
                try:
                    produto = Produto.objects.create(
                        nome=nome_produto,
                        quantidade_estoque=1,
                        is_active=True
                    )
                    ImagemProduto.objects.create(
                        produto=produto,
                        imagem=arquivo,
                        usuario=request.user
                    )
                    produtos_criados += 1
                except Exception as e:
                    erros.append(f"{arquivo.name}: {str(e)}")

        if produtos_criados > 0:
            messages.success(request, f'{produtos_criados} produto(s) criado(s) com sucesso!')
        
        if erros:
            for erro in erros:
                messages.error(request, erro)

        return redirect('upload_lote')


@method_decorator(csrf_exempt, name='dispatch')
class UploadZipView(LoginRequiredMixin, View):
    template_name = 'upload_zip.html'
    login_url = '/login/'

    def get(self, request):
        if request.user.cargo == 'cliente_nivel_2':
            messages.error(request, 'Você não tem permissão para fazer upload de imagens.')
            return redirect('home')
        return render(request, self.template_name)

    def post(self, request):
        if request.user.cargo == 'cliente_nivel_2':
            messages.error(request, 'Você não tem permissão para fazer upload de imagens.')
            return redirect('home')
        
        arquivo_zip = request.FILES.get('arquivo_zip')

        if not arquivo_zip:
            messages.error(request, 'Selecione um arquivo ZIP.')
            return redirect('upload_zip')

        try:
            produtos_criados = 0
            erros = []
            
            with zipfile.ZipFile(arquivo_zip) as zf:
                for nome_arquivo in zf.namelist():
                    if nome_arquivo.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                        try:
                            dados = zf.read(nome_arquivo)
                            nome_final = nome_arquivo.split('/')[-1]
                            arquivo = io.BytesIO(dados)
                            arquivo.name = nome_final
                            
                            nome_produto = extrair_nome_produto(nome_final)
                            
                            produto = Produto.objects.create(
                                nome=nome_produto,
                                quantidade_estoque=1,
                                is_active=True
                            )
                            ImagemProduto.objects.create(
                                produto=produto,
                                imagem=arquivo,
                                usuario=request.user
                            )
                            produtos_criados += 1
                        except Exception as e:
                            erros.append(f"{nome_arquivo}: {str(e)}")

            if produtos_criados > 0:
                messages.success(request, f'{produtos_criados} produto(s) criado(s) com sucesso!')
            
            if erros:
                for erro in erros:
                    messages.error(request, erro)
                    
        except zipfile.BadZipFile:
            messages.error(request, 'O arquivo enviado não é um ZIP válido.')
        except Exception as e:
            messages.error(request, f'Erro ao processar arquivo: {str(e)}')

        return redirect('upload_zip')


class ReservarProdutoView(LoginRequiredMixin, View):
    login_url = '/login/'

    def post(self, request, produto_id):
        from accounts.models import Usuario, Cargo
        
        produto = get_object_or_404(Produto, id=produto_id)
        
        nome = request.POST.get('nome', '').strip()
        nome_miniatura = request.POST.get('nome_miniatura', '').strip()
        nome_album_str = request.POST.get('nome_album', '').strip()
        valor_venda = request.POST.get('valor_venda', '').strip()
        cliente_id = request.POST.get('cliente_id', '').strip()
        
        if produto.status == 'disponivel':
            is_vendedor = request.user.cargo in [Cargo.VENDEDOR_NIVEL_1, Cargo.VENDEDOR_NIVEL_2]
            
            if is_vendedor and cliente_id:
                if not nome_miniatura or not nome_album_str or valor_venda == '':
                    messages.error(request, 'Preencha todos os campos para confirmar a reserva.')
                    return redirect('galeria_estoque')
            else:
                if not nome or not nome_miniatura or not nome_album_str or valor_venda == '':
                    messages.error(request, 'Preencha todos os campos para confirmar a reserva.')
                    return redirect('galeria_estoque')
            
            try:
                nome_album = datetime.strptime(nome_album_str, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, 'Data inválida.')
                return redirect('galeria_estoque')
            
            produto.status = 'reservada'
            produto.reservado_por = request.user
            
            if request.user.cargo in [Cargo.VENDEDOR_NIVEL_1, Cargo.VENDEDOR_NIVEL_2]:
                if cliente_id:
                    cliente = get_object_or_404(Usuario, id=cliente_id)
                    produto.cliente_reservado = cliente
                    produto.nome_reserva = cliente.username
                else:
                    produto.nome_reserva = nome
            else:
                produto.nome_reserva = nome
            produto.nome_album = nome_album
            produto.nome = nome_miniatura
            produto.preco = Decimal(valor_venda)
            produto.save()
            messages.success(request, f'{produto.nome} reservado com sucesso!')
        elif produto.status == 'reservada' and produto.reservado_por == request.user:
            if nome_miniatura:
                produto.nome = nome_miniatura
            if valor_venda:
                produto.preco = Decimal(valor_venda)
            produto.status = 'disponivel'
            produto.reservado_por = None
            produto.cliente_reservado = None
            produto.nome_reserva = ''
            produto.nome_album = None
            produto.save()
            messages.success(request, f'{produto.nome} liberado da reserva.')
            messages.success(request, f'{produto.nome} liberado da reserva.')
        else:
            messages.error(request, 'Este produto não está disponível para reserva.')
        
        return redirect('galeria_estoque')


class ExcluirProdutoView(LoginRequiredMixin, View):
    login_url = '/login/'

    def post(self, request, produto_id):
        produto = get_object_or_404(Produto, id=produto_id)
        
        if request.user.cargo not in ['staff', 'vendedor_nivel_1']:
            if not produto.imagem or produto.imagem.usuario != request.user:
                messages.error(request, 'Você não tem permissão para excluir este produto.')
                return redirect('galeria_estoque')
        
        nome_produto = produto.nome
        produto.delete()
        registrar_log('EXCLUSÃO', request.user.username, f"Produto excluído: {nome_produto} (ID: {produto_id})")
        messages.success(request, 'Produto excluído com sucesso!')
        return redirect('galeria_estoque')


class EditarNomeProdutoView(LoginRequiredMixin, View):
    login_url = '/login/'

    def post(self, request, produto_id):
        produto = get_object_or_404(Produto, id=produto_id)
        
        if request.user.cargo not in ['staff', 'vendedor_nivel_1']:
            if not produto.imagem or produto.imagem.usuario != request.user:
                messages.error(request, 'Você não tem permissão para editar este produto.')
                return redirect('galeria_estoque')
        
        novo_nome = request.POST.get('nome', '').strip()
        preco_str = request.POST.get('preco', '').strip()
        
        if novo_nome:
            produto.nome = novo_nome
        if preco_str:
            produto.preco = Decimal(preco_str)
        elif preco_str == '':
            produto.preco = None
            
        produto.save()
        messages.success(request, f'Atualizado com sucesso!')
        return redirect('galeria_estoque')


class ExcluirLoteView(LoginRequiredMixin, View):
    login_url = '/login/'

    def post(self, request):
        ids = request.POST.getlist('produtos_selecionados')
        
        if not ids:
            messages.error(request, 'Nenhum produto selecionado.')
            return redirect('galeria_estoque')
        
        excluidos = 0
        erros = []
        
        for produto_id in ids:
            try:
                produto = Produto.objects.get(id=produto_id)
                
                pode_excluir = False
                if request.user.cargo in ['staff', 'vendedor_nivel_1']:
                    pode_excluir = True
                elif produto.imagem and produto.imagem.usuario == request.user:
                    pode_excluir = True
                
                if pode_excluir:
                    nome_produto = produto.nome
                    produto.delete()
                    registrar_log('EXCLUSÃO', request.user.username, f"Produto excluído: {nome_produto} (ID: {produto_id})")
                    excluidos += 1
                else:
                    erros.append(f"ID {produto_id}: Sem permissão")
            except Produto.DoesNotExist:
                erros.append(f"ID {produto_id}: Não encontrado")
            except Exception as e:
                erros.append(f"ID {produto_id}: {str(e)}")
        
        if excluidos > 0:
            messages.success(request, f'{excluidos} produto(s) excluído(s) com sucesso!')
        
        if erros:
            for erro in erros:
                messages.error(request, erro)
        
        return redirect('galeria_estoque')