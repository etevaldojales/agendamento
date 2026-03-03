import sys
import os
import mysql.connector
from mysql.connector import errorcode

# Adiciona o diretório raiz ao path para encontrar o módulo config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_CONFIG

def get_db_connection():
    """Cria e retorna uma conexão com o banco de dados."""
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            buffered=True
        )
        return conn
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Erro: Usuário ou senha do banco de dados inválidos.")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print(f"Erro: O banco de dados '{DB_CONFIG['database']}' não existe.")
        else:
            print(f"Erro ao conectar ao banco de dados: {err}")
        return None

def create_database_if_not_exists(cursor, db_name):
    """Cria o banco de dados se ele não existir."""
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` DEFAULT CHARACTER SET utf8mb4")
    print(f"Banco de dados '{db_name}' verificado/criado.")

def create_agendamentos_table(cursor):
    """Cria a tabela de agendamentos."""
    table_name = 'agendamentos'
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS `{table_name}` (
        `id` INT AUTO_INCREMENT PRIMARY KEY,
        `nome_cliente` VARCHAR(255) NOT NULL,
        `email_cliente` VARCHAR(255),
        `telefone_cliente` VARCHAR(20),
        `data_agendamento` DATE NOT NULL,
        `hora_agendamento` TIME NOT NULL,
        `descricao` TEXT,
        `usuario_id` INT NOT NULL,
        `criado_em` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        `deleted_at` DATETIME DEFAULT NULL,
        UNIQUE KEY `idx_data_hora` (`data_agendamento`, `hora_agendamento`, `usuario_id`),
        FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE RESTRICT
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    cursor.execute(create_table_query)
    print(f"Tabela '{table_name}' verificada/criada.")

def add_usuario_id_column(cursor):
    """Adiciona a coluna usuario_id na tabela agendamentos se não existir."""
    try:
        cursor.execute("SELECT usuario_id FROM agendamentos LIMIT 1")
        cursor.fetchone()  # Consome o resultado para evitar "Unread result found"
    except mysql.connector.Error:
        # Coluna não existe, vamos adicioná-la
        # Primeiro adiciona como nullable para evitar erro com registros existentes
        cursor.execute("ALTER TABLE agendamentos ADD COLUMN usuario_id INT NULL AFTER descricao")
        
        # Atualiza registros existentes para ter um usuario_id válido (1)
        cursor.execute("UPDATE agendamentos SET usuario_id = 1 WHERE usuario_id IS NULL")
        
        # Altera a coluna para NOT NULL
        cursor.execute("ALTER TABLE agendamentos MODIFY COLUMN usuario_id INT NOT NULL")
        
        # Adiciona a chave estrangeira
        cursor.execute("ALTER TABLE agendamentos ADD FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT")
        
        print("Coluna 'usuario_id' adicionada à tabela 'agendamentos'.")

def create_usuarios_table(cursor):
    """Cria a tabela de usuários."""
    table_name = 'usuarios'
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS `{table_name}` (
        `id` INT AUTO_INCREMENT PRIMARY KEY,
        `nome` VARCHAR(255) NOT NULL,
        `username` VARCHAR(255) NOT NULL UNIQUE,
        `password_hash` VARCHAR(255) NOT NULL,
        `papel` ENUM('admin', 'usuario') NOT NULL DEFAULT 'usuario',
        `criado_em` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        `deleted_at` DATETIME DEFAULT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    cursor.execute(create_table_query)
    print(f"Tabela '{table_name}' verificada/criada.")

def add_papel_column(cursor):
    """Adiciona a coluna papel na tabela usuarios se não existir."""
    try:
        cursor.execute("SELECT papel FROM usuarios LIMIT 1")
        cursor.fetchone()  # Consome o resultado para evitar "Unread result found"
    except mysql.connector.Error:
        # Coluna não existe, vamos adicioná-la
        cursor.execute("ALTER TABLE usuarios ADD COLUMN papel ENUM('admin', 'usuario') NOT NULL DEFAULT 'usuario' AFTER password_hash")
        print("Coluna 'papel' adicionada à tabela 'usuarios'.")


def init_db():
    """Cria o banco de dados e todas as tabelas se não existirem."""
    try:
        # Conecta ao MySQL sem especificar o banco de dados para criar o DB
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()
        
        create_database_if_not_exists(cursor, DB_CONFIG['database'])
        
        cursor.close()
        conn.close()

        # Conecta ao banco de dados específico para criar as tabelas
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            create_agendamentos_table(cursor)
            create_usuarios_table(cursor)
            add_usuario_id_column(cursor)
            add_papel_column(cursor)
            conn.commit()
            cursor.close()
            conn.close()

    except mysql.connector.Error as err:
        print(f"Falha ao inicializar o banco de dados: {err}")

if __name__ == '__main__':
    print("Inicializando o banco de dados...")
    init_db()
    print("Inicialização concluída.")
