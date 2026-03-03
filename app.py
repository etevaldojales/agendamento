from flask import Flask, render_template, request, redirect, url_for, flash, session, g
import functools
import math
from models.database import get_db_connection
from models.usuario import set_password, check_password

app = Flask(__name__)
app.secret_key = b'_5#y2L"F4Q8z\n\xec]/'

# --- ACL (Access Control List) ---

def is_admin():
    """Retorna True se o usuário atual é admin."""
    return g.user and g.user.get('papel') == 'admin'

def is_owner(user_id):
    """Retorna True se o usuário atual é o proprietário do recurso."""
    return g.user and g.user.get('id') == user_id

def admin_required(view):
    """Decorator que verifica se o usuário é admin."""
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('login'))
        if not is_admin():
            flash('Acesso restrito a administradores.', 'danger')
            return redirect(url_for('index'))
        return view(**kwargs)
    return wrapped_view

def login_required(view):
    """Decorator que redireciona para a tela de login se o usuário não estiver logado."""
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('login'))
        return view(**kwargs)
    return wrapped_view

@app.context_processor
def inject_user():
    """Injeta variáveis globais para os templates."""
    return dict(
        is_admin=is_admin() if g.user else False,
        current_user_id=g.user['id'] if g.user else None
    )

@app.before_request
def load_logged_in_user():
    """Se um user_id está na sessão, carrega o usuário do DB e o armazena em g.user."""
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM usuarios WHERE id = %s AND deleted_at IS NULL', (user_id,))
        g.user = cursor.fetchone()
        cursor.close()
        conn.close()

@app.route('/login', methods=('GET', 'POST'))
def login():
    """Loga um usuário registrado."""
    if g.user:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        error = None
        cursor.execute('SELECT * FROM usuarios WHERE username = %s AND deleted_at IS NULL', (username,))
        user = cursor.fetchone()

        if user is None:
            error = 'Nome de usuário ou senha incorretos.'
        elif not check_password(user['password_hash'], password):
            error = 'Nome de usuário ou senha incorretos.'

        if error is None:
            session.clear()
            session['user_id'] = user['id']
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('index'))

        flash(error, 'danger')
        cursor.close()
        conn.close()

    return render_template('login.html')

@app.route('/logout')
def logout():
    """Limpa a sessão atual."""
    session.clear()
    flash('Você foi desconectado.', 'info')
    return redirect(url_for('login'))

# --- CRUD de Usuários ---

@app.route('/register', methods=('GET', 'POST'))
def register():
    """Registra um novo usuário."""
    if request.method == 'POST':
        nome = request.form['nome']
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        error = None

        if not username:
            error = 'Nome de usuário é obrigatório.'
        elif not password:
            error = 'Senha é obrigatória.'

        if error is None:
            try:
                cursor.execute(
                    'INSERT INTO usuarios (nome, username, password_hash, papel) VALUES (%s, %s, %s, %s)',
                    (nome, username, set_password(password), 'usuario')
                )
                conn.commit()
            except conn.IntegrityError:
                error = f"Usuário {username} já está registrado."
            else:
                # Se o registro for feito por um admin, redireciona para a lista
                if g.user:
                    flash('Usuário criado com sucesso!', 'success')
                    return redirect(url_for('list_usuarios'))
                # Se for auto-registro
                flash('Usuário criado com sucesso! Por favor, faça o login.', 'success')
                return redirect(url_for('login'))
        
        flash(error, 'danger')
        cursor.close()
        conn.close()

    return render_template('register.html')

@app.route('/usuarios')
@admin_required
def list_usuarios():
    page = request.args.get('page', 1, type=int)
    PER_PAGE = 10
    offset = (page - 1) * PER_PAGE

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Obter o total de usuários para a paginação
    cursor.execute('SELECT COUNT(*) as count FROM usuarios WHERE deleted_at IS NULL')
    total_usuarios = cursor.fetchone()['count']
    total_pages = math.ceil(total_usuarios / PER_PAGE)

    # Obter os usuários da página atual
    cursor.execute(
        'SELECT id, nome, username, papel, criado_em FROM usuarios WHERE deleted_at IS NULL ORDER BY nome LIMIT %s OFFSET %s',
        (PER_PAGE, offset)
    )
    usuarios = cursor.fetchall()

    cursor.close()
    conn.close()
    
    return render_template('usuarios.html', usuarios=usuarios, page=page, total_pages=total_pages)

@app.route('/usuarios/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_usuario(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT id, nome, username, papel FROM usuarios WHERE id = %s AND deleted_at IS NULL', (id,))
    usuario = cursor.fetchone()
    cursor.close()

    if not usuario:
        flash('Usuário não encontrado.', 'warning')
        return redirect(url_for('list_usuarios'))

    if request.method == 'POST':
        nome = request.form['nome']
        username = request.form['username']
        password = request.form.get('password')
        papel = request.form.get('papel', 'usuario')
        
        update_cursor = conn.cursor()
        error = None
        
        try:
            if password:
                # Se uma nova senha foi fornecida, atualiza o hash
                update_cursor.execute(
                    "UPDATE usuarios SET nome = %s, username = %s, password_hash = %s, papel = %s WHERE id = %s",
                    (nome, username, set_password(password), papel, id)
                )
            else:
                # Caso contrário, atualiza apenas nome, username e papel
                update_cursor.execute(
                    "UPDATE usuarios SET nome = %s, username = %s, papel = %s WHERE id = %s",
                    (nome, username, papel, id)
                )
            conn.commit()
        except conn.IntegrityError:
            error = f"O nome de usuário '{username}' já existe."
        
        update_cursor.close()
        conn.close()

        if error:
            flash(error, 'danger')
        else:
            flash('Usuário atualizado com sucesso!', 'success')
            return redirect(url_for('list_usuarios'))

    return render_template('edit_usuario.html', usuario=usuario)

@app.route('/usuarios/delete/<int:id>')
@admin_required
def delete_usuario(id):
    # Regra de negócio: não permitir que o usuário se auto-delete
    if g.user and g.user['id'] == id:
        flash('Você não pode excluir seu próprio usuário.', 'danger')
        return redirect(url_for('list_usuarios'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE usuarios SET deleted_at = NOW() WHERE id = %s', (id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Usuário excluído com sucesso!', 'success')
    return redirect(url_for('list_usuarios'))


# --- CRUD de Agendamentos ---

@app.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    PER_PAGE = 10
    offset = (page - 1) * PER_PAGE
    
    conn = get_db_connection()
    agendamentos = []
    total_agendamentos = 0

    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Se for admin, mostra todos os agendamentos
        # Se for usuário comum, mostra apenas os seus próprios agendamentos
        if is_admin():
            query_count = 'SELECT COUNT(*) as count FROM agendamentos WHERE deleted_at IS NULL'
            query = """
                SELECT a.*, u.nome as usuario_nome, u.username as usuario_username
                FROM agendamentos a
                LEFT JOIN usuarios u ON a.usuario_id = u.id
                WHERE a.deleted_at IS NULL 
                ORDER BY a.data_agendamento, a.hora_agendamento
                LIMIT %s OFFSET %s
            """
        else:
            query_count = 'SELECT COUNT(*) as count FROM agendamentos WHERE deleted_at IS NULL AND usuario_id = %s'
            query = """
                SELECT a.*, u.nome as usuario_nome, u.username as usuario_username
                FROM agendamentos a
                LEFT JOIN usuarios u ON a.usuario_id = u.id
                WHERE a.deleted_at IS NULL AND a.usuario_id = %s
                ORDER BY a.data_agendamento, a.hora_agendamento
                LIMIT %s OFFSET %s
            """
        
        # Obter o total de itens para calcular as páginas
        if is_admin():
            cursor.execute(query_count)
        else:
            cursor.execute(query_count, (g.user['id'],))
        total_agendamentos = cursor.fetchone()['count']
        
        # Obter os itens da página atual com dados do usuário
        if is_admin():
            cursor.execute(query, (PER_PAGE, offset))
        else:
            cursor.execute(query, (g.user['id'], PER_PAGE, offset))
        agendamentos = cursor.fetchall()
        
        cursor.close()
        conn.close()

    total_pages = math.ceil(total_agendamentos / PER_PAGE) if total_agendamentos > 0 else 1

    return render_template('index.html', 
                           agendamentos=agendamentos, 
                           page=page, 
                           total_pages=total_pages)

def check_conflict(conn, data_agendamento, hora_agendamento, exclude_id=None):
    """
    Verifica se já existe um agendamento no mesmo horário.
    Retorna True se houver conflito, False se não houver.
    """
    cursor = conn.cursor(dictionary=True)
    
    if exclude_id:
        query = """
            SELECT id FROM agendamentos 
            WHERE data_agendamento = %s 
            AND hora_agendamento = %s 
            AND deleted_at IS NULL 
            AND id != %s
            LIMIT 1
        """
        cursor.execute(query, (data_agendamento, hora_agendamento, exclude_id))
    else:
        query = """
            SELECT id FROM agendamentos 
            WHERE data_agendamento = %s 
            AND hora_agendamento = %s 
            AND deleted_at IS NULL
            LIMIT 1
        """
        cursor.execute(query, (data_agendamento, hora_agendamento))
    
    result = cursor.fetchone()
    cursor.close()
    return result is not None


@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_agendamento():
    if request.method == 'POST':
        nome_cliente = request.form['nome_cliente']
        email_cliente = request.form.get('email_cliente')
        telefone_cliente = request.form.get('telefone_cliente')
        data_agendamento = request.form['data_agendamento']
        hora_agendamento = request.form['hora_agendamento']
        descricao = request.form.get('descricao')

        conn = get_db_connection()
        if conn:
            # Verifica se já existe agendamento neste horário
            if check_conflict(conn, data_agendamento, hora_agendamento):
                conn.close()
                flash('Já existe um agendamento marcado para este horário. Por favor, escolha outro horário.', 'danger')
                return redirect(url_for('add_agendamento'))
            
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO agendamentos 
                (nome_cliente, email_cliente, telefone_cliente, data_agendamento, hora_agendamento, descricao, usuario_id) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (nome_cliente, email_cliente, telefone_cliente, data_agendamento, hora_agendamento, descricao, g.user['id'])
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash('Agendamento criado com sucesso!', 'success')
            return redirect(url_for('index'))
    
    return render_template('add_agendamento.html')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_agendamento(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Primeiro, verifica se o agendamento existe
    cursor.execute('SELECT * FROM agendamentos WHERE id = %s AND deleted_at IS NULL', (id,))
    agendamento = cursor.fetchone()
    
    if not agendamento:
        cursor.close()
        conn.close()
        flash('Agendamento não encontrado ou já foi excluído.', 'warning')
        return redirect(url_for('index'))
    
    # Verifica se o usuário tem permissão para editar (owner ou admin)
    if not is_admin() and agendamento['usuario_id'] != g.user['id']:
        cursor.close()
        conn.close()
        flash('Você não tem permissão para editar este agendamento.', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        nome_cliente = request.form['nome_cliente']
        email_cliente = request.form.get('email_cliente')
        telefone_cliente = request.form.get('telefone_cliente')
        data_agendamento = request.form['data_agendamento']
        hora_agendamento = request.form['hora_agendamento']
        descricao = request.form.get('descricao')
        
        # Verifica se já existe agendamento neste horário (excluindo o atual)
        if check_conflict(conn, data_agendamento, hora_agendamento, exclude_id=id):
            cursor.close()
            conn.close()
            flash('Já existe um agendamento marcado para este horário. Por favor, escolha outro horário.', 'danger')
            return redirect(url_for('edit_agendamento', id=id))
        
        update_cursor = conn.cursor()
        update_cursor.execute(
            """
            UPDATE agendamentos SET
            nome_cliente = %s,
            email_cliente = %s,
            telefone_cliente = %s,
            data_agendamento = %s,
            hora_agendamento = %s,
            descricao = %s,
            usuario_id = %s
            WHERE id = %s
            """,
            (nome_cliente, email_cliente, telefone_cliente, data_agendamento, hora_agendamento, descricao, g.user['id'], id)
        )
        conn.commit()
        update_cursor.close()
        cursor.close()
        conn.close()
        flash('Agendamento atualizado com sucesso!', 'success')
        
        return redirect(url_for('index'))
    
    cursor.close()
    conn.close()
    
    # Convert date and time to string for the form
    if agendamento and agendamento['data_agendamento']:
        agendamento['data_agendamento'] = agendamento['data_agendamento'].strftime('%Y-%m-%d')
    if agendamento and agendamento['hora_agendamento']:
        # timedelta to string
        agendamento['hora_agendamento'] = str(agendamento['hora_agendamento'])


    return render_template('edit_agendamento.html', agendamento=agendamento)


@app.route('/delete/<int:id>')
@login_required
def delete_agendamento(id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Primeiro verifica se o agendamento existe
        cursor.execute('SELECT usuario_id FROM agendamentos WHERE id = %s AND deleted_at IS NULL', (id,))
        agendamento = cursor.fetchone()
        
        if not agendamento:
            cursor.close()
            conn.close()
            flash('Agendamento não encontrado ou já foi excluído.', 'warning')
            return redirect(url_for('index'))
        
        # Verifica se o usuário tem permissão para excluir (owner ou admin)
        if not is_admin() and agendamento['usuario_id'] != g.user['id']:
            cursor.close()
            conn.close()
            flash('Você não tem permissão para excluir este agendamento.', 'danger')
            return redirect(url_for('index'))
        
        cursor.execute('UPDATE agendamentos SET deleted_at = NOW() WHERE id = %s', (id,))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Agendamento excluído com sucesso!', 'success')
    return redirect(url_for('index'))


# --- Relatórios (Admin only) ---

@app.route('/relatorios')
@admin_required
def relatorios():
    """Página principal de relatórios."""
    return render_template('relatorios.html')


@app.route('/relatorios/dados')
@admin_required
def relatorios_dados():
    """Retorna dados dos agendamentos para os relatórios em formato JSON."""
    from datetime import datetime, timedelta
    
    data_inicio = request.args.get('data_inicio')
    data_fim = request.args.get('data_fim')
    tipo_relatorio = request.args.get('tipo', 'mensal')
    
    conn = get_db_connection()
    if not conn:
        return {'error': 'Erro ao conectar ao banco de dados'}, 500
    
    cursor = conn.cursor(dictionary=True)
    
    # Default dates: current month
    if not data_inicio:
        today = datetime.now()
        data_inicio = today.replace(day=1).strftime('%Y-%m-%d')
    if not data_fim:
        data_fim = datetime.now().strftime('%Y-%m-%d')
    
    # Query base
    base_query = """
        SELECT a.id, a.nome_cliente, a.data_agendamento, a.hora_agendamento, 
               a.descricao, a.usuario_id, u.nome as usuario_nome
        FROM agendamentos a
        LEFT JOIN usuarios u ON a.usuario_id = u.id
        WHERE a.deleted_at IS NULL 
        AND a.data_agendamento BETWEEN %s AND %s
    """
    
    # Get all data for the period
    cursor.execute(base_query, (data_inicio, data_fim))
    agendamentos = cursor.fetchall()
    
    # Process data based on report type
    result = {
        'agendamentos': [],
        'estatisticas': {
            'total': len(agendamentos),
            'por_usuario': {},
            'por_dia': {},
            'por_mes': {},
        }
    }
    
    for ag in agendamentos:
        # Format agendamento
        result['agendamentos'].append({
            'id': ag['id'],
            'nome_cliente': ag['nome_cliente'],
            'data_agendamento': ag['data_agendamento'].strftime('%Y-%m-%d') if ag['data_agendamento'] else None,
            'hora_agendamento': str(ag['hora_agendamento']) if ag['hora_agendamento'] else None,
            'usuario_nome': ag['usuario_nome'],
            'descricao': ag['descricao']
        })
        
        # Statistics by user
        usuario_nome = ag['usuario_nome'] or 'Desconhecido'
        result['estatisticas']['por_usuario'][usuario_nome] = result['estatisticas']['por_usuario'].get(usuario_nome, 0) + 1
        
        # Statistics by day
        if ag['data_agendamento']:
            dia = ag['data_agendamento'].strftime('%Y-%m-%d')
            result['estatisticas']['por_dia'][dia] = result['estatisticas']['por_dia'].get(dia, 0) + 1
            
            # Statistics by month
            mes = ag['data_agendamento'].strftime('%Y-%m')
            result['estatisticas']['por_mes'][mes] = result['estatisticas']['por_mes'].get(mes, 0) + 1
    
    cursor.close()
    conn.close()
    
    return result


@app.route('/relatorios/usuarios')
@admin_required
def relatorios_usuarios():
    """Retorna dados dos usuários para os relatórios."""
    conn = get_db_connection()
    if not conn:
        return {'error': 'Erro ao conectar ao banco de dados'}, 500
    
    cursor = conn.cursor(dictionary=True)
    
    # Get users with appointment counts
    query = """
        SELECT u.id, u.nome, u.username, u.papel, u.criado_em,
               COUNT(a.id) as total_agendamentos
        FROM usuarios u
        LEFT JOIN agendamentos a ON u.id = a.usuario_id AND a.deleted_at IS NULL
        WHERE u.deleted_at IS NULL
        GROUP BY u.id, u.nome, u.username, u.papel, u.criado_em
        ORDER BY total_agendamentos DESC
    """
    cursor.execute(query)
    usuarios = cursor.fetchall()
    
    result = []
    for u in usuarios:
        result.append({
            'id': u['id'],
            'nome': u['nome'],
            'username': u['username'],
            'papel': u['papel'],
            'criado_em': u['criado_em'].strftime('%Y-%m-%d') if u['criado_em'] else None,
            'total_agendamentos': u['total_agendamentos'] or 0
        })
    
    cursor.close()
    conn.close()
    
    return result


if __name__ == '__main__':
    # Para inicializar o banco de dados pela primeira vez, 
    # execute o seguinte comando no terminal, na raiz do projeto:
    # python -m models.database
    app.run(debug=True)
