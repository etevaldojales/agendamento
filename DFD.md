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
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│   │  Login   │  │ Register │  │Dashboard │  │  CRUD    │  │  Logout  │  │
│   │  Form    │  │  Form    │  │  Page    │  │Agendamentos│ │          │  │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  │
│        │             │             │             │             │        │
│        └─────────────┴─────────────┴─────────────┴─────────────┘        │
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
│                      │           │             │                        │
│                      │  ┌────────▼────────┐   │                        │
│                      │  │  Relatórios     │   │                        │
│                      │  │  (Admin only)   │   │                        │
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
                    │  │   - password_hash     │  │
                    │  │   - papel             │  │
                    │  │   - criado_em          │  │
                    │  │   - deleted_at        │  │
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

### 2.2 Gerenciamento de Agendamentos (CRUD) - Com Detecção de Conflitos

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
          │  2. Verifica papel do usuário            │
          │     (admin vs usuario)                   │
          │                                          │
          │  3. SELECT COUNT(*) FROM agendamentos    │
          │     WHERE deleted_at IS NULL             │
          │     + (usuario_id = ? se não admin)     │
          │◀─────────────────────────────────────────
          │                                          │
          │  4. SELECT * FROM agendamentos           │
          │     ORDER BY data, hora                  │
          │     LIMIT X OFFSET Y                      │
          │◀─────────────────────────────────────────
          │                                          │
          │  5. Renderiza index.html com dados       │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           CRIAR AGENDAMENTO               │
          │═══════════════════════════════════════════│
          │  6. GET /add (Formulário)                 │
          │─────────────────────────────────────────▶
          │                                          │
          │  7. Renderiza add_agendamento.html       │
          │◀─────────────────────────────────────────
          │                                          │
          │  8. POST /add (dados do formulário)     │
          │─────────────────────────────────────────▶
          │                                          │
          │  9. Verifica conflito de horário:         │
          │     SELECT id FROM agendamentos           │
          │     WHERE data_agendamento = ?           │
          │     AND hora_agendamento = ?             │
          │     AND deleted_at IS NULL                │
          │◀─────────────────────────────────────────
          │                                          │
          │     ┌──────────────┐                      │
          │     │  CONFLITO?   │                      │
          │     └──────┬───────┘                      │
          │            │                               │
│          ▼           ▼                               │
│    ┌─────────┐  ┌─────────┐                        │
│    │  SIM    │  │  NÃO    │                        │
│    └────┬────┘  └────┬────┘                        │
│         │            │                               │
│         │     ┌──────┴──────┐                       │
│         │     │INSERT INTO  │                       │
│         │     │agendamentos │                       │
│         │     └──────┬──────┘                       │
│         │            │                               │
│    10. Flash     11. Redirect to /                  │
│    Error + Redir                          │
│         │            │                               │
```

### 2.3 Gerenciamento de Usuários (CRUD) - Com RBAC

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
          │           ACESSO À PÁGINA DE USUÁRIOS     │
          │═══════════════════════════════════════════│
          │  1. GET /usuarios                         │
          │─────────────────────────────────────────▶
          │                                          │
          │  2. Verifica @admin_required             │
          │     (papel = 'admin')                    │
          │                                          │
          │     ┌──────────────┐                      │
          │     │  É ADMIN?   │                      │
          │     └──────┬───────┘                      │
          │            │                               │
│          ▼           ▼                               │
│    ┌─────────┐  ┌─────────┐                        │
│    │  SIM    │  │  NÃO    │                        │
│    └────┬────┘  └────┬────┘                        │
│         │            │                               │
│    3. SELECT    3. Redirect                        │
│    COUNT/SELECT │ to /index                        │
│    FROM usuarios│ + Flash Error                    │
│         │            │                               │
          │            │                               │
          │═══════════════════════════════════════════│
          │           EDITAR USUÁRIO                  │
          │═══════════════════════════════════════════│
          │  4. POST /usuarios/edit/<id>            │
          │─────────────────────────────────────────▶
          │                                          │
          │  5. UPDATE usuarios SET... WHERE id     │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           EXCLUIR USUÁRIO                 │
          │═══════════════════════════════════════════│
          │  6. GET /usuarios/delete/<id>            │
          │─────────────────────────────────────────▶
          │                                          │
          │  7. Verifica auto-exclusão:              │
          │     g.user['id'] == id?                  │
          │                                          │
          │     ┌──────────────┐                      │
          │     │  AUTO-EXCL.? │                      │
          │     └──────┬───────┘                      │
          │            │                               │
│          ▼           ▼                               │
│    ┌─────────┐  ┌─────────┐                        │
│    │  SIM    │  │  NÃO    │                        │
│    └────┬────┘  └────┬────┘                        │
│         │            │                               │
│    8. Flash    9. UPDATE                           │
│    Error +    usuarios SET                         │
│    Redirect   deleted_at = NOW()                   │
│         │            │                               │
```

### 2.4 Relatórios (Admin Only)

```
┌─────────────────────────────────────────────────────────────────┐
│                 PROCESSO: RELATÓRIOS                            │
└─────────────────────────────────────────────────────────────────┘

   ┌──────────────┐                          ┌──────────────┐
   │   Admin      │                          │     MySQL    │
   │  (Browser)   │                          │  Database    │
   └──────┬───────┘                          └──────┬───────┘
          │                                          │
          │  1. GET /relatorios                     │
          │─────────────────────────────────────────▶
          │                                          │
          │  2. Verifica @admin_required            │
          │                                          │
          │  3. Renderiza relatorios.html           │
          │◀─────────────────────────────────────────
          │                                          │
          │═══════════════════════════════════════════│
          │           DADOS DOS RELATÓRIOS            │
          │═══════════════════════════════════════════│
          │  4. GET /relatorios/dados               │
          │     ?data_inicio=...&data_fim=...       │
          │─────────────────────────────────────────▶
          │                                          │
          │  5. SELECT a.*, u.nome as usuario_nome │
          │     FROM agendamentos a                  │
          │     LEFT JOIN usuarios u                │
          │     WHERE a.deleted_at IS NULL          │
          │     AND a.data_agendamento BETWEEN     │
          │     data_inicio AND data_fim            │
          │◀─────────────────────────────────────────
          │                                          │
          │  6. Calcula estatísticas:               │
          │     - Total por usuário                  │
          │     - Total por dia                      │
          │     - Total por mês                      │
          │                                          │
          │  7. Retorna JSON com dados              │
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
2. Flask verifica função do usuário (admin/usuario)
3. Se admin: retorna todos agendamentos
4. Se usuário: retorna apenas agendamentos propios
5. Sistema calcula paginação
6. Dados são renderizados em tabela HTML

### Fluxo 3: Detecção de Conflitos
1. Usuário tenta criar agendamento
2. Sistema verifica se já existe agendamento no mesmo horário
3. Se conflito: exibe mensagem de erro
4. Se livre: permite agendamento

### Fluxo 4: Controle de Acesso (RBAC)
1. Usuário tenta acessar rota protegida
2. Sistema verifica autenticação (session)
3. Se rota exige admin: verifica papel do usuário
4. Se não autorizado: redireciona com mensagem de erro

### Fluxo 5: Gerenciamento de Usuários
1. Usuário com papel 'admin' acessa /usuarios
2. Flask lista todos os usuários com paginação
3. Admin pode criar/editar/excluir usuários
4. Sistema impede auto-exclusão

### Fluxo 6: Relatórios
1. Usuário admin acessa /relatorios
2. Seleciona período (data_inicio, data_fim)
3. Sistema retorna dados em JSON
4. Frontend exibe estatísticas:
   - Total de agendamentos por usuário
   - Total de agendamentos por dia
   - Total de agendamentos por mês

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
│ papel           │ VARCHAR(50)      │ Função (admin/usuario)      │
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
│ descricao        │ TEXT             │ Descrição do serviço       │
│ usuario_id       │ INT (FK)         │ Usuário que criou          │
│ criado_em        │ TIMESTAMP        │ Data de criação            │
│ deleted_at       │ DATETIME         │ Data de exclusão (soft)    │
└──────────────────┴──────────────────┴────────────────────────────┘
```

---

## Legenda

- **DFD**: Data Flow Diagram (Diagrama de Fluxo de Dados)
- **AI**: Auto Increment
- **PK**: Primary Key (Chave Primária)
- **FK**: Foreign Key (Chave Estrangeira)
- **RBAC**: Role-Based Access Control (Controle de Acesso Baseado em Funções)
- **Soft Delete**: Exclusão lógica (marcação de registro como excluído)
- **CRUD**: Create, Read, Update, Delete
