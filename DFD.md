# Diagramas de Fluxo de Dados (DFD)

## Visão Geral do Sistema

O Sistema de Agendamento é uma aplicação web para gerenciamento de agendamentos de clientes. O sistema segue uma arquitetura cliente-servidor onde:

- **Cliente**: Navegador web (Bootstrap 5 para interface)
- **Servidor**: Flask (Python) processando requisições HTTP
- **Banco de Dados**: MySQL para persistência de dados

---

## Nível 0: Contexto do Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                    SISTEMA DE AGENDAMENTO                        │
│                                                                  │
│  ┌──────────┐     ┌─────────────────────┐     ┌────────────┐  │
│  │          │     │                     │     │            │  │
│  │  Usuário │────▶│   Aplicação Flask   │────▶│   MySQL    │  │
│  │ (Browser)│◀────│                     │◀────│  Database  │  │
│  │          │     │                     │     │            │  │
│  └──────────┘     └─────────────────────┘     └────────────┘  │
│       │                    │                       │          │
│       │                    │                       │          │
│       │         HTML/CSS/JS                      │          │
│       │◀───────────────────▶                      │          │
└─────────────────────────────────────────────────────────────────┘
```

### Entidades Externas:
- **Usuário**: Pessoa que acessa o sistema via navegador

### Processos:
- **Aplicação Flask**: Processa requisições, executa lógica de negócio e interage com o banco de dados

### Data Stores:
- **MySQL Database**: Armazena agendamentos e usuários

---

## Nível 1: Principais Processos

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         USUÁRIO (Browser)                                │
│                                                                          │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│   │  Login   │  │ Register │  │Dashboard │  │  CRUD    │  │  Logout  │ │
│   │  Form    │  │  Form    │  │  Page    │  │Agendamentos│ │          │ │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘ │
│        │             │             │             │             │       │
│        └─────────────┴─────────────┴─────────────┴─────────────┘       │
│                                    │                                    │
│                                    ▼                                    │
│                      ┌─────────────────────────┐                        │
│                      │    FLASK APPLICATION    │                        │
│                      │                         │                        │
│                      │  ┌───────────────────┐  │                        │
│                      │  │  Autenticação     │  │                        │
│                      │  │  (Session)        │  │                        │
│                      │  └───────────────────┘  │                        │
│                      │           │             │                        │
│                      │  ┌────────▼────────┐   │                        │
│                      │  │  Gerenciamento   │   │                        │
│                      │  │  de Agendamentos │   │                        │
│                      │  └────────┬────────┘   │                        │
│                      │           │             │                        │
│                      │  ┌────────▼────────┐   │                        │
│                      │  │  Gerenciamento  │   │                        │
│                      │  │  de Usuários    │   │                        │
│                      │  └───────────────────┘  │                        │
│                      └───────────┬─────────────┘                        │
│                                  │                                      │
└──────────────────────────────────┼──────────────────────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │      MySQL Database          │
                    │                              │
                    │  ┌────────────────────────┐  │
                    │  │   Tabela: usuarios     │  │
                    │  │   - id                 │  │
                    │  │   - nome               │  │
                    │  │   - username           │  │
                    │  │   - password_hash      │  │
                    │  │   - criado_em          │  │
                    │  │   - deleted_at         │  │
                    │  └────────────────────────┘  │
                    │                              │
                    │  ┌────────────────────────┐  │
                    │  │   Tabela: agendamentos │  │
                    │  │   - id                 │  │
                    │  │   - nome_cliente       │  │
                    │  │   - email_cliente      │  │
                    │  │   - telefone_cliente   │  │
                    │  │   - data_agendamento   │  │
                    │  │   - hora_agendamento   │  │
                    │  │   - descricao          │  │
                    │  │   - usuario_id         │  │
                    │  │   - criado_em          │  │
                    │  │   - deleted_at         │  │
                    │  └────────────────────────┘  │
                    └─────────────────────────────┘
```

---

## Nível 2: Fluxo de Dados por Processo

### 2.1 Autenticação

```
┌─────────────────────────────────────────────────────────────────┐
│                    PROCESSO: AUTENTICAÇÃO                       │
└─────────────────────────────────────────────────────────────────┘

   ┌──────────────┐                          ┌──────────────┐
   │   Usuário    │                          │  Sessão do   │
   │  (Browser)   │                          │   Flask      │
   └──────┬───────┘                          └──────┬───────┘
          │                                          │
          │  1. GET /login (Requisição HTTP)         │
          │─────────────────────────────────────────▶
          │                                          │
          │  2. Renderiza template login.html       │
          │◀─────────────────────────────────────────
          │                                          │
          │  3. POST /login (credentials)           │
          │─────────────────────────────────────────▶
          │                                          │
          │            ┌──────────────┐               │
          │            │   Valida     │               │
          │            │  Credenciais │               │
          │            └──────┬───────┘               │
          │                   │                       │
          │                   ▼                       │
          │          ┌────────────────┐               │
          │          │  MySQL:        │               │
          │          │ SELECT usuarios│               │
          │          │ WHERE username │               │
          │          └───────┬────────┘               │
          │                  │                        │
          │         ┌────────▼────────┐               │
          │         │ Retorna dados   │               │
          │         │ do usuário      │               │
          │         └────────┬────────┘               │
          │                  │                        │
          │         ┌────────▼────────┐               │
          │         │ Valida senha    │               │
          │         │ (check_password)│               │
          │         └────────┬────────┘               │
          │                  │                        │
          │           ┌──────┴──────┐                  │
          │           │             │                  │
│          ▼           ▼             ▼                  │
│    ┌─────────┐  ┌─────────┐  ┌─────────┐             │
│    │  Login  │  │ Login   │  │ Erro de │             │
│    │ Sucesso │  │ Falha   │  │ Login   │             │
│    └────┬────┘  └────┬────┘  └────┬────┘             │
│         │            │            │                   │
│         │     ┌──────┴──────┐      │                   │
│         │     │session.clear│      │                   │
│         │     └──────┬──────┘      │                   │
│         │            │             │                   │
│         │     ┌──────┴──────┐      │                   │
│         │     │session['   │      │                   │
│         │     │user_id']   │      │                   │
│         │     └──────┬──────┘      │                   │
│         │            │             │                   │
│    4. Redirect      │         4. Flash              │
│    to /index        │         Message               │
│    + Set Cookie     │                             │
│         │            │             │                   │
└─────────┼────────────┼─────────────┼───────────────────┘
          │            │             │
```

### 2.2 Gerenciamento de Agendamentos (CRUD)

```
┌─────────────────────────────────────────────────────────────────┐
│            PROCESSO: GERENCIAMENTO DE AGENDAMENTOS             │
└─────────────────────────────────────────────────────────────────┘

   ┌──────────────┐                          ┌──────────────┐
   │   Usuário    │                          │     MySQL    │
   │  (Browser)   │                          │  Database    │
   └──────┬───────┘                          └──────┬───────┘
          │                                          │
          │═══════════════════════════════════════════│
          │           LISTAR AGENDAMENTOS             │
          │═══════════════════════════════════════════│
          │  1. GET / (Lista com paginação)          │
          │─────────────────────────────────────────▶
          │                                          │
          │  2. SELECT COUNT(*) FROM agendamentos    │
          │◀─────────────────────────────────────────
          │                                          │
          │  3. SELECT * FROM agendamentos           │
          │     ORDER BY data, hora                  │
          │     LIMIT X OFFSET Y                      │
          │◀─────────────────────────────────────────
          │                                          │
          │  4. Renderiza index.html com dados       │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           CRIAR AGENDAMENTO               │
          │═══════════════════════════════════════════│
          │  5. GET /add (Formulário)                 │
          │─────────────────────────────────────────▶
          │                                          │
          │  6. Renderiza add_agendamento.html       │
          │◀─────────────────────────────────────────
          │                                          │
          │  7. POST /add (dados do formulário)       │
          │─────────────────────────────────────────▶
          │                                          │
          │  8. INSERT INTO agendamentos VALUES(...) │
          │◀─────────────────────────────────────────
          │                                          │
          │  9. Redirect to / (sucesso)              │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           EDITAR AGENDAMENTO               │
          │═══════════════════════════════════════════│
          │  10. GET /edit/<id> (Formulário)          │
          │─────────────────────────────────────────▶
          │                                          │
          │  11. SELECT * FROM agendamentos WHERE id  │
          │◀─────────────────────────────────────────
          │                                          │
          │  12. Renderiza edit_agendamento.html     │
          │◀─────────────────────────────────────────
          │                                          │
          │  13. POST /edit/<id> (dados atualizados) │
          │─────────────────────────────────────────▶
          │                                          │
          │  14. UPDATE agendamentos SET... WHERE id │
          │◀─────────────────────────────────────────
          │                                          │
          │  15. Redirect to / (sucesso)              │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           EXCLUIR AGENDAMENTO              │
          │═══════════════════════════════════════════│
          │  16. GET /delete/<id>                     │
          │─────────────────────────────────────────▶
          │                                          │
          │  17. UPDATE agendamentos SET              │
          │      deleted_at = NOW() WHERE id         │
          │◀─────────────────────────────────────────
          │                                          │
          │  18. Redirect to / (sucesso)              │
          │◀─────────────────────────────────────────
          │                                          │
```

### 2.3 Gerenciamento de Usuários (CRUD)

```
┌─────────────────────────────────────────────────────────────────┐
│              PROCESSO: GERENCIAMENTO DE USUÁRIOS               │
└─────────────────────────────────────────────────────────────────┘

   ┌──────────────┐                          ┌──────────────┐
   │   Usuário    │                          │     MySQL    │
   │  (Browser)   │                          │  Database    │
   └──────┬───────┘                          └──────┬───────┘
          │                                          │
          │═══════════════════════════════════════════│
          │           REGISTRAR USUÁRIO               │
          │═══════════════════════════════════════════│
          │  1. GET /register (Formulário)            │
          │─────────────────────────────────────────▶
          │                                          │
          │  2. Renderiza register.html              │
          │◀─────────────────────────────────────────
          │                                          │
          │  3. POST /register (dados)               │
          │─────────────────────────────────────────▶
          │                                          │
          │  4. Valida dados (username, password)    │
          │                                          │
          │  5. Hash da senha (set_password)         │
          │                                          │
          │  6. INSERT INTO usuarios VALUES(...)     │
          │◀─────────────────────────────────────────
          │                                          │
          │  7. Redirect to /login ou /usuarios      │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           LISTAR USUÁRIOS                 │
          │═══════════════════════════════════════════│
          │  8. GET /usuarios (Lista com paginação)  │
          │─────────────────────────────────────────▶
          │                                          │
          │  9. SELECT COUNT(*) FROM usuarios        │
          │◀─────────────────────────────────────────
          │                                          │
          │  10. SELECT * FROM usuarios              │
          │      ORDER BY nome                       │
          │      LIMIT X OFFSET Y                    │
          │◀─────────────────────────────────────────
          │                                          │
          │  11. Renderiza usuarios.html com dados   │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           EDITAR USUÁRIO                  │
          │═══════════════════════════════════════════│
          │  12. GET /usuarios/edit/<id>             │
          │─────────────────────────────────────────▶
          │                                          │
          │  13. SELECT * FROM usuarios WHERE id     │
          │◀─────────────────────────────────────────
          │                                          │
          │  14. Renderiza edit_usuario.html         │
          │◀─────────────────────────────────────────
          │                                          │
          │  15. POST /usuarios/edit/<id>            │
          │─────────────────────────────────────────▶
          │                                          │
          │  16. UPDATE usuarios SET... WHERE id     │
          │◀─────────────────────────────────────────
          │                                          │
          │  17. Redirect to /usuarios (sucesso)     │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           EXCLUIR USUÁRIO                 │
          │═══════════════════════════════════════════│
          │  18. GET /usuarios/delete/<id>            │
          │─────────────────────────────────────────▶
          │                                          │
          │  19. Verifica se não é auto-exclusão     │
          │      (g.user['id'] != id)                 │
          │                                          │
          │  20. UPDATE usuarios SET                  │
          │      deleted_at = NOW() WHERE id         │
          │◀─────────────────────────────────────────
          │                                          │
          │  21. Redirect to /usuarios (sucesso)      │
          │◀─────────────────────────────────────────
          │                                          │
```

---

## Descrição dos Fluxos de Dados

### Fluxo 1: Autenticação
1. Usuário acessa página de login
2. Flask renderiza formulário de login
3. Usuário submete credenciais (username/senha)
4. Flask valida credenciais contra banco de dados
5. Se válido: cria sessão e redireciona para dashboard
6. Se inválido: exibe mensagem de erro

### Fluxo 2: Gerenciamento de Agendamentos
1. Usuário logado acessa página inicial
2. Flask consulta agendamentos com paginação
3. Dados são renderizados em tabela HTML
4. Usuário pode criar/editar/excluir agendamentos
5. Todas as operações são persistidas no banco de dados

### Fluxo 3: Gerenciamento de Usuários
1. Usuário logado acessa список de usuários
2. Flask consulta usuários com paginação
3. Usuário pode criar/editar/excluir usuários
4. Soft delete marca registros como excluídos
5. Não permite auto-exclusão do usuário logado

---

## Tabelas de Banco de Dados

### usuarios
```
┌─────────────────┬──────────────────┬────────────────────────────┐
│     Campo       │      Tipo        │         Descrição          │
├─────────────────┼──────────────────┼────────────────────────────┤
│ id              │ INT (PK, AI)     │ Identificador único         │
│ nome            │ VARCHAR(255)     │ Nome completo               │
│ username        │ VARCHAR(255)     │ Nome de usuário (único)     │
│ password_hash   │ VARCHAR(255)     │ Hash da senha               │
│ criado_em       │ TIMESTAMP        │ Data de criação             │
│ deleted_at      │ DATETIME         │ Data de exclusão (soft)    │
└─────────────────┴──────────────────┴────────────────────────────┘
```

### agendamentos
```
┌──────────────────┬──────────────────┬────────────────────────────┐
│      Campo       │      Tipo        │         Descrição          │
├──────────────────┼──────────────────┼────────────────────────────┤
│ id               │ INT (PK, AI)     │ Identificador único         │
│ nome_cliente     │ VARCHAR(255)     │ Nome do cliente             │
│ email_cliente    │ VARCHAR(255)     │ Email do cliente            │
│ telefone_cliente │ VARCHAR(20)      │ Telefone do cliente         │
│ data_agendamento │ DATE             │ Data do agendamento         │
│ hora_agendamento │ TIME             │ Hora do agendamento         │
│ descricao        │ TEXT             │ Descrição do serviço        │
│ usuario_id       │ INT (FK)         │ Usuário que criou           │
│ criado_em        │ TIMESTAMP        │ Data de criação             │
│ deleted_at       │ DATETIME         │ Data de exclusão (soft)    │
└──────────────────┴──────────────────┴────────────────────────────┘
```

---

## Legenda

- **DFD**: Data Flow Diagram (Diagrama de Fluxo de Dados)
- **AI**: Auto Increment
- **PK**: Primary Key (Chave Primária)
- **Soft Delete**: Exclusão lógica (marcação de registro como excluído)
- **CRUD**: Create, Read, Update, Delete
