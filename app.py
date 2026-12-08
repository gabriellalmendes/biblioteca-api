"""Aplicação principal da API Biblioteca.
Desenvolvido por: Gabriella Lima Mendes
"""
import os
import click
from flask import Flask, jsonify
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp
from database import init_db, get_db
from werkzeug.security import generate_password_hash

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "chave-local-troque-em-producao")
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", app.config["SECRET_KEY"])
    app.config["DATABASE"] = os.getenv("DATABASE_PATH", os.path.join(app.root_path, "biblioteca.db"))

    init_db(app)

    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)
    app.register_blueprint(auth_bp)

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"erro": "Recurso ou rota não encontrado."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify({"erro": "Método HTTP não permitido para esta rota."}), 405

    @app.errorhandler(500)
    def internal_error(_error):
        return jsonify({"erro": "Erro interno do servidor."}), 500

    @app.cli.command("criar-admin")
    @click.option("--nome", prompt="Nome do administrador")
    @click.option("--email", prompt="E-mail do administrador")
    @click.password_option()
    def criar_admin(nome, email, password):
        """Cria uma conta administradora inicial."""
        db = get_db()
        existente = db.execute("SELECT id FROM usuarios WHERE email = ?", (email,)).fetchone()
        if existente:
            click.echo("Já existe um usuário com esse e-mail.")
            return
        db.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, 'administrador')",
            (nome, email, generate_password_hash(password))
        )
        db.commit()
        click.echo("Administrador criado com sucesso.")

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
