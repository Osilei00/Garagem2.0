# PRD - Garagem 2.0

## 1. Visão Geral do Produto

**Nome:** Garagem 2.0  
**Tipo:** Sistema Web Django para Gestão de Miniaturas de Carros  
**Resumo:** Plataforma para gerenciamento de estoque de miniaturas de carros, com sistema de reservas para clientes e controle de acesso por níveis de usuário.  
**Usuários Alvo:** Vendedores, revendedores e clientes colecionadores de miniaturas.

---

## 2. Estrura de Usuários e Cargos

| Cargo | Descrição | Permissões |
|-------|-----------|------------|
| **Staff** | Administrador do sistema | Acesso total: visualiza todo estoque, gerencia todos os usuários, faz upload, reservas, edições e exclusões em qualquer produto |
| **Vendedor Nível 1** | Vendedor principal | Ver todo estoque, gerenciar usuários, fazer upload de imagens, fazer reservas para qualquer cliente |
| **Vendedor Nível 2** | Revendedor/subordinado | Ver estoque apenas de clientes cadastrados por ele, fazer upload, fazer reservas para seus clientes |
| **Cliente Nível 1** | Cliente preferencial | Ver suas próprias miniaturas e as reservadas para ele |
| **Cliente Nível 2** | Cliente padrão | Ver suas próprias miniaturas e reservadas, **não pode** fazer upload de imagens |

---

## 3. Modelos de Dados

### 3.1 Usuario (accounts.Usuario)
- **Herança:** AbstractUser
- **Campos:**
  - `cargo`: Choice (Staff, Vendedor Nível 1, Vendedor Nível 2, Cliente Nível 1, Cliente Nível 2)
  - `telefone`: CharField
  - `cpf`: CharField
  - `data_nascimento`: DateField
  - `endereco`: TextField
  - `cadastrado_por`: ForeignKey (auto-referência) - vincula vendedor que cadastrou o cliente

### 3.2 Produto (catalogo.Produto)
- **Campos:**
  - `nome`: CharField - nome da miniatura
  - `descricao`: TextField
  - `categoria`: ForeignKey (Categoria)
  - `marca`: ForeignKey (Marca)
  - `ano`: PositiveIntegerField
  - `cor`: CharField
  - `preco`: DecimalField
  - `quantidade_estoque`: PositiveIntegerField
  - `status`: Choice (disponivel, reservada, reservado, vendido)
  - `reservado_por`: ForeignKey (Usuario) - quem fez a reserva
  - `cliente_reservado`: ForeignKey (Usuario) - para quem a miniatura foi reservada
  - `nome_reserva`: CharField - nome do cliente no momento da reserva
  - `nome_album`: DateField - data do álbum
  - `is_active`: BooleanField

### 3.3 ImagemProduto (catalogo.ImagemProduto)
- **Campos:**
  - `produto`: OneToOneField (Produto)
  - `imagem`: ImageField
  - `usuario`: ForeignKey (Usuario) - quem fez upload

### 3.4 Categoria e Marca
- Modelos simples para categorização de produtos

---

## 4. Funcionalidades Principais

### 4.1 Galeria do Estoque
- Lista de todas as miniaturas com imagem, nome, status, preço
- Filtro por busca (nome), usuário
- Paginação (24 itens por página)
- Lightbox para visualização de imagem

### 4.2 Sistema de Reserva
- **Para Vendedores (Nível 1 e 2):**
  - Seleção obrigatória do cliente
  - Preenchimento: nome da miniatura, valor de venda, data do álbum
  - O cliente vinculado verá a miniatura em sua galeria
  
- **Para Clientes:**
  - Campo para informar nome
  - Mesmo fluxo de reserva

### 4.3 Upload de Imagens
- **Upload Lote:** Múltiplas imagens simultaneamente
- **Upload ZIP:** Extrai imagens de arquivo ZIP
- **Validação:** Apenas imagens (png, jpg, jpeg, gif, webp)
- **Nome Automático:** Extraído do nome do arquivo

### 4.4 Gerenciamento de Usuários
- Apenas Vendedores Nível 1 e 2 têm acesso
- Vendedor Nível 2 gerencia apenas seus clientes cadastrados

### 4.5 Controle de Acesso por Permissão

**Filtragem de Produtos:**
- Vendedor Nível 1: vê todo o estoque
- Vendedor Nível 2: vê produtos dos clientes que cadastrou + próprios
- Cliente Nível 1/2: vê próprias miniaturas + reservadas para ele

**Ações de Edição e Exclusão:**
- Staff: pode editar/excluir qualquer produto (individual ou em lote)
- Vendedor Nível 1: pode editar/excluir qualquer produto (individual ou em lote)
- Vendedor Nível 2: **pode editar/excluir apenas produtos que ele próprio fez upload**. Não pode editar/excluir produtos de outros usuários (mesmo que estejam em sua rede de clientes)
- Cliente Nível 1: pode editar apenas seus próprios produtos
- Cliente Nível 2: apenas visualização e reservas

**Exclusão em Lote:**
- Checkbox em cada miniatura para seleção
- Botão flutuante "Excluir Selecionados" aparece quando 1+ itens selecionados
- Staff e Vendedor Nível 1: podem excluir qualquer item selecionado
- Demais usuários: apenas itens que postaram podem ser selecionados para exclusão
- Log de exclusões gravado em `log.txt`

**Menu Upload:**
- Oculto para Cliente Nível 2
- Bloqueado também no backend

---

## 5. Fluxo de Reservas

```
1. Vendedor acessa Galeria do Estoque
2. Clica em "Reservar" em uma miniatura disponível
3. Popup abre com:
   - Select "Cliente" (obrigatório para vendedores)
   - Input "Nome da Miniatura"
   - Input "Valor da Venda"
   - Input "Data do Álbum"
4. Ao confirmar:
   - Status muda para "reservada"
   - Campo reservado_por = vendedor atual
   - Campo cliente_reservado = cliente selecionado
   - Cliente verá a miniatura em seu login
```

---

## 6. Tecnologias

- **Backend:** Django 6.0
- **Banco de Dados:** SQLite3
- **Frontend:** Bootstrap 5.3, Bootstrap Icons
- **Python:** 3.13

---

## 7. Estrura de Pastas

```
garagem2.0/
├── accounts/           # App de usuários
│   ├── models.py      # Modelo Usuario
│   ├── views.py
│   ├── admin.py
│   └── migrations/
├── catalogo/           # App de produtos
│   ├── models.py      # Produto, ImagemProduto, Categoria, Marca
│   ├── views.py      # Todas as views
│   ├── urls.py
│   ├── admin.py
│   └── migrations/
├── templates/         # Templates HTML
│   ├── base.html
│   ├── galeria_estoque.html
│   ├── home.html
│   └── ...
├── App/               # Configurações Django
│   ├── settings.py
│   └── urls.py
├── manage.py
└── requirements.txt
```

---

## 8. Histórico de Versão

| Versão | Data | Alterações |
|--------|------|------------|
| 1.0 | Início | Sistema base com upload, reservas, controle de acesso |
| 1.1 | Abril/2026 | Adicionado campo cliente_reservado, simplificado popup de reserva |
| 1.2 | Abril/2026 | Bloqueado upload para Cliente Nível 2 |

---

## 9. Requisitos Futuros (Roadmap)

- [ ] Sistema de login com redes sociais
- [ ] Sistema de notifications push
- [ ] Relatórios de vendas por período
- [ ] Exportação de catálogo em PDF
- [ ] Sistema de favoritose wishlist
- [ ] Chat entre vendedor e cliente
- [ ] App mobile (React Native/Flutter)
- [ ] Sistema de pagamento integrado
- [ ] Controle de estoque com alertas
- [ ] Histórico completo de transações
