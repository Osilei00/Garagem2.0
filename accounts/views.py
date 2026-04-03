from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import get_user_model
from .models import Cargo

Usuario = get_user_model()

def listar_usuarios(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    usuarios = []
    permitir_cadastrar = False
    
    if request.user.cargo == Cargo.STAFF:
        usuarios = Usuario.objects.all()
        permitir_cadastrar = True
    elif request.user.cargo == Cargo.VENDEDOR_NIVEL_1:
        usuarios = Usuario.objects.filter(cargo__in=[Cargo.VENDEDOR_NIVEL_2, Cargo.CLIENTE_NIVEL_1, Cargo.CLIENTE_NIVEL_2])
        permitir_cadastrar = True
    elif request.user.cargo == Cargo.VENDEDOR_NIVEL_2:
        usuarios = Usuario.objects.filter(cadastrado_por=request.user, cargo=Cargo.CLIENTE_NIVEL_2)
        permitir_cadastrar = True
    
    return render(request, 'gerenciar_usuarios.html', {
        'usuarios': usuarios,
        'permitir_cadastrar': permitir_cadastrar,
    })

def cadastrar_usuario(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        cargo = request.POST.get('cargo')
        
        if Usuario.objects.filter(username=username).exists():
            messages.error(request, 'Usuário já existe.')
            return redirect('gerenciar_usuarios')
        
        if request.user.cargo == Cargo.STAFF:
            if cargo not in [Cargo.VENDEDOR_NIVEL_1, Cargo.VENDEDOR_NIVEL_2, Cargo.CLIENTE_NIVEL_1, Cargo.CLIENTE_NIVEL_2]:
                messages.error(request, 'Cargo inválido.')
                return redirect('gerenciar_usuarios')
        elif request.user.cargo == Cargo.VENDEDOR_NIVEL_1:
            if cargo not in [Cargo.VENDEDOR_NIVEL_2, Cargo.CLIENTE_NIVEL_1, Cargo.CLIENTE_NIVEL_2]:
                messages.error(request, 'Cargo inválido.')
                return redirect('gerenciar_usuarios')
        elif request.user.cargo == Cargo.VENDEDOR_NIVEL_2:
            if cargo != Cargo.CLIENTE_NIVEL_2:
                messages.error(request, 'Você só pode cadastrar clientes nível 2.')
                return redirect('gerenciar_usuarios')
        
        usuario = Usuario.objects.create_user(
            username=username,
            email=email,
            password=password,
            cargo=cargo,
            cadastrado_por=request.user
        )
        messages.success(request, f'Usuário {username} cadastrado com sucesso!')
        return redirect('gerenciar_usuarios')
    
    return redirect('gerenciar_usuarios')
