from flask import Flask, render_template, request, redirect, url_for
import requests
import time
from functools import wraps

app = Flask(__name__)

# Configurações
API_BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5

# Decorator para tratamento de erros
def handle_errors(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except requests.exceptions.Timeout:
            return render_template('erro.html', 
                                 mensagem="⏱️ A requisição demorou muito. Verifique sua conexão.",
                                 titulo="Erro de Timeout"), 504
        except requests.exceptions.ConnectionError:
            return render_template('erro.html',
                                 mensagem="🔌 Não foi possível conectar ao servidor.",
                                 titulo="Erro de Conexão"), 503
        except Exception as e:
            return render_template('erro.html',
                                 mensagem=f"❌ Erro inesperado: {str(e)}",
                                 titulo="Erro"), 500
    return decorated_function

# Models (Classes Python)
class Usuario:
    def __init__(self, id, nome, email, empresa, cidade):
        self.id = id
        self.nome = nome
        self.email = email
        self.empresa = empresa
        self.cidade = cidade

class Postagem:
    def __init__(self, id, usuarioId, titulo, corpo):
        self.id = id
        self.usuarioId = usuarioId
        self.titulo = titulo
        self.corpo = corpo
    
    def get_resumo(self):
        return self.corpo[:150] + '...' if len(self.corpo) > 150 else self.corpo

class Comentario:
    def __init__(self, id, postagemId, nome, email, corpo):
        self.id = id
        self.postagemId = postagemId
        self.nome = nome
        self.email = email
        self.corpo = corpo

# Rotas
@app.route('/')
def index():
    """Página inicial"""
    return render_template('index.html')

@app.route('/usuarios')
@handle_errors
def listar_usuarios():
    """Lista todos os usuários"""
    response = requests.get(f"{API_BASE_URL}/users", timeout=TIMEOUT)
    
    if response.status_code != 200:
        return render_template('erro.html', 
                             mensagem=f"Erro HTTP {response.status_code} ao carregar usuários"), response.status_code
    
    dados = response.json()
    usuarios = []
    for user in dados:
        usuario = Usuario(
            user['id'],
            user['name'],
            user['email'],
            user['company']['name'],
            user['address']['city']
        )
        usuarios.append(usuario)
    
    return render_template('usuarios.html', usuarios=usuarios)

@app.route('/usuario/<int:usuario_id>/postagens')
@handle_errors
def postagens_usuario(usuario_id):
    """Postagens de um usuário específico"""
    # Buscar dados do usuário
    user_response = requests.get(f"{API_BASE_URL}/users/{usuario_id}", timeout=TIMEOUT)
    
    if user_response.status_code != 200:
        return render_template('erro.html',
                             mensagem="Usuário não encontrado"), 404
    
    user_data = user_response.json()
    usuario = Usuario(
        user_data['id'],
        user_data['name'],
        user_data['email'],
        user_data['company']['name'],
        user_data['address']['city']
    )
    
    # Buscar postagens do usuário
    posts_response = requests.get(f"{API_BASE_URL}/posts", 
                                 params={'userId': usuario_id},
                                 timeout=TIMEOUT)
    
    if posts_response.status_code != 200:
        return render_template('erro.html',
                             mensagem="Erro ao carregar postagens"), posts_response.status_code
    
    posts_data = posts_response.json()
    postagens = []
    for post in posts_data:
        postagem = Postagem(
            post['id'],
            post['userId'],
            post['title'],
            post['body']
        )
        postagens.append(postagem)
    
    return render_template('postagens.html', 
                         usuario=usuario,
                         postagens=postagens)

@app.route('/postagem/<int:postagem_id>/comentarios')
@handle_errors
def comentarios_postagem(postagem_id):
    """Comentários de uma postagem"""
    # Buscar dados da postagem
    post_response = requests.get(f"{API_BASE_URL}/posts/{postagem_id}", timeout=TIMEOUT)
    
    if post_response.status_code != 200:
        return render_template('erro.html',
                             mensagem="Postagem não encontrada"), 404
    
    post_data = post_response.json()
    postagem = Postagem(
        post_data['id'],
        post_data['userId'],
        post_data['title'],
        post_data['body']
    )
    
    # Buscar comentários
    comments_response = requests.get(f"{API_BASE_URL}/comments",
                                    params={'postId': postagem_id},
                                    timeout=TIMEOUT)
    
    if comments_response.status_code != 200:
        return render_template('erro.html',
                             mensagem="Erro ao carregar comentários"), comments_response.status_code
    
    comments_data = comments_response.json()
    comentarios = []
    for comment in comments_data:
        comentario = Comentario(
            comment['id'],
            comment['postId'],
            comment['name'],
            comment['email'],
            comment['body']
        )
        comentarios.append(comentario)
    
    return render_template('comentarios.html',
                         postagem=postagem,
                         comentarios=comentarios)

if __name__ == '__main__':
    app.run(debug=True, port=5000)