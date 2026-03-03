# Sistema de Agendamento

Uma aplicação web Flask para gerenciamento de agendamentos de clientes.

## Tecnologias

- **Backend**: Flask (Python)
- **Banco de Dados**: MySQL
- **Frontend**: HTML, CSS (Bootstrap 5), JavaScript
- **Autenticação**: Session-based

## Pré-requisitos

- Python 3.8+
- MySQL 5.7+
- pip

## Instalação

1. Clone o repositório:
```
bash
git clone <repositorio-url>
cd agendamento
```

2. Crie um ambiente virtual e ative-o:
```
bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. Instale as dependências:
```
bash
pip install flask mysql-connector-python
```

4. Configure o banco de dados em `config.py`:
```
python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'seu_usuario',
    'password': 'sua_senha',
    'database': 'dbsisagenda'
}
```

5. Inicialize o banco de dados:
```
bash
python -m models.database
```

6. Execute a aplicação:
```
bash
python app.py
```

7. Acesse no navegador: `http://localhost:5000`

## Estrutura do Projeto

```
agendamento/
├── app.py                  # Aplicação principal Flask
├── config.py              # Configurações do banco de dados
├── models/
│   ├── database.py        # Conexão e inicialização do banco
│   ├── agendamento.py     # Modelo de agendamento
│   └── usuario.py         # Modelo de usuário
├── templates/             # Arquivos HTML (Jinja2)
│   ├── base.html          # Template base
│   ├── index.html         # Página inicial (lista de agendamentos)
│   ├── add_agendamento.html
│   ├── edit_agendamento.html
│   ├── login.html
│   ├── register.html
│   ├── usuarios.html
│   ├── edit_usuario.html
│   └── macros.html
└── static/                # Arquivos estáticos (CSS, JS, imagens)
```

## Funcionalidades

### Autenticação
- Registro de novos usuários
- Login com username e senha
- Logout
- Proteção de rotas com decorator `@login_required`

### Gerenciamento de Agendamentos
- Criar novo agendamento (cliente, email, telefone, data, hora, descrição)
- Listar agendamentos com paginação
- Editar agendamento existente
- Excluir agendamento (soft delete)

### Gerenciamento de Usuários
- Criar novo usuário
- Listar usuários com paginação
- Editar usuário (nome, username, senha, papel)
- Excluir usuário (soft delete)
- Proteção contra auto-exclusão
- Somente administradores podem gerenciar usuários

### Controle de Acesso (RBAC)
- Sistema de funções: `admin` e `usuario`
- Administradores podem:
  - Visualizar todos os agendamentos do sistema
  - Criar, editar e excluir qualquer agendamento
  - Acessar relatórios e estatísticas
  - Gerenciar usuários (criar, editar, excluir)
- Usuários comuns podem:
  - Visualizar apenas seus próprios agendamentos
  - Criar, editar e excluir apenas seus próprios agendamentos

### Relatórios
- Dashboard de relatórios (apenas admin)
- Estatísticas por período (data_inicio, data_fim)
- Total de agendamentos por usuário
- Total de agendamentos por dia
- Total de agendamentos por mês
- Visualização de dados em formato JSON

### Recursos Avançados
- Detecção de conflitos: impede agendamento no mesmo horário
- Soft delete: dados não são removidos do banco
- Paginação em todas as listas
- Feedback visual com mensagens flash (Bootstrap alerts)

## Banco de Dados

### Tabela `agendamentos`
| Campo | Tipo | Descrição |
|-------|------|------------|
| id | INT | Chave primária |
| nome_cliente | VARCHAR(255) | Nome do cliente |
| email_cliente | VARCHAR(255) | Email do cliente |
| telefone_cliente | VARCHAR(20) | Telefone do cliente |
| data_agendamento | DATE | Data do agendamento |
| hora_agendamento | TIME | Hora do agendamento |
| descricao | TEXT | Descrição do serviço |
| usuario_id | INT | Chave estrangeira (usuário que criou) |
| criado_em | TIMESTAMP | Data de criação |
| deleted_at | DATETIME | Data de exclusão (soft delete) |

### Tabela `usuarios`
| Campo | Tipo | Descrição |
|-------|------|------------|
| id | INT | Chave primária |
| nome | VARCHAR(255) | Nome do usuário |
| username | VARCHAR(255) | Nome de usuário (único) |
| password_hash | VARCHAR(255) | Hash da senha |
| papel | VARCHAR(50) | Função do usuário (admin/usuario) |
| criado_em | TIMESTAMP | Data de criação |
| deleted_at | DATETIME | Data de exclusão (soft delete) |

## Rotas

| Método | Rota | Descrição |
|--------|------|------------|
| GET/POST | `/login` | Login de usuário |
| GET/POST | `/logout` | Logout de usuário |
| GET/POST | `/register` | Registro de novo usuário |
| GET | `/` | Lista de agendamentos (protegido) |
| GET/POST | `/add` | Criar agendamento (protegido) |
| GET/POST | `/edit/<id>` | Editar agendamento (protegido) |
| GET | `/delete/<id>` | Excluir agendamento (protegido) |
| GET | `/usuarios` | Lista de usuários (protegido) |
| GET/POST | `/usuarios/edit/<id>` | Editar usuário (protegido) |
| GET | `/usuarios/delete/<id>` | Excluir usuário (protegido) |
| GET | `/relatorios` | Dashboard de relatórios (admin) |
| GET | `/relatorios/dados` | Dados dos agendamentos para relatórios (admin) |
| GET | `/relatorios/usuarios` | Dados dos usuários para relatórios (admin) |

## Licença

MIT License
