from werkzeug.security import generate_password_hash, check_password_hash

# Funções para serem usadas futuramente nas rotas de usuário
def set_password(password):
    """Gera um hash de senha."""
    return generate_password_hash(password)

def check_password(pwhash, password):
    """Verifica se a senha corresponde ao hash."""
    return check_password_hash(pwhash, password)
