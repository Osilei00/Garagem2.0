from django.db import models
from django.contrib.auth.models import AbstractUser


class Cargo(models.TextChoices):
    STAFF = 'staff', 'Staff'
    VENDEDOR_NIVEL_1 = 'vendedor_nivel_1', 'Vendedor Nível 1'
    VENDEDOR_NIVEL_2 = 'vendedor_nivel_2', 'Vendedor Nível 2'
    CLIENTE_NIVEL_1 = 'cliente_nivel_1', 'Cliente Nível 1'
    CLIENTE_NIVEL_2 = 'cliente_nivel_2', 'Cliente Nível 2'


class Usuario(AbstractUser):
    cargo = models.CharField(
        max_length=20,
        choices=Cargo.choices,
        default=Cargo.CLIENTE_NIVEL_2,
        verbose_name='Cargo'
    )
    telefone = models.CharField(max_length=20, blank=True, verbose_name='Telefone')
    cpf = models.CharField(max_length=14, blank=True, verbose_name='CPF')
    data_nascimento = models.DateField(null=True, blank=True, verbose_name='Data de Nascimento')
    endereco = models.TextField(blank=True, verbose_name='Endereço')
    cadastrado_por = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='clientes_cadastrados')

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'

    def __str__(self):
        return f"{self.get_cargo_display()} - {self.username}"