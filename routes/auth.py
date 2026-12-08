"""Cadastro, login e proteção JWT.
Desenvolvido por: Gabriella Lima Mendes
"""
from functools import wraps
from flask import Blueprint, request, jsonify, current_app, g
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
import jwt
from datetime import datetime, timedelta, timezone

auth_bp = Blueprint("auth", __name__)

def token_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        parts = header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"erro": "Token ausente. Envie Authorization: Bearer <token>."}), 401
        try:
            payload = jwt.decode(
                parts[1], current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"]
            )
            user = get_db().execute(
                "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
                (payload.get("sub"),)
            ).fetchone()
            if user is None:
                raise jwt.InvalidTokenError()
            g.usuario = dict(user)
        except jwt.ExpiredSignatureError:
            return jsonify({"erro": "Token expirado."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"erro": "Token inválido."}), 401
        return func(*args, **kwargs)
    return wrapper

def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if g.usuario.get("perfil") != "administrador":
            return jsonify({"erro": "Acesso permitido somente a administradores."}), 403
        return func(*args, **kwargs)
    return wrapper

@auth_bp.post("/cadastro")
def cadastro():
    data = request.get_json(silent=True) or {}
    nome, email, senha = data.get("nome"), data.get("email"), data.get("senha")
    if not all(isinstance(v, str) and v.strip() for v in (nome, email, senha)):
        return jsonify({"erro": "Informe nome, email e senha."}), 400
    if len(senha) < 6:
        return jsonify({"erro": "A senha deve ter pelo menos 6 caracteres."}), 400
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, 'usuario')",
            (nome.strip(), email.strip().lower(), generate_password_hash(senha))
        )
        db.commit()
    except Exception:
        db.rollback()
        return jsonify({"erro": "Este e-mail já está cadastrado ou os dados são inválidos."}), 409
    return jsonify({"mensagem": "Usuário cadastrado com sucesso.", "id": cursor.lastrowid,
                    "nome": nome.strip(), "email": email.strip().lower(),
                    "perfil": "usuario"}), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email, senha = data.get("email"), data.get("senha")
    if not email or not senha:
        return jsonify({"erro": "Informe email e senha."}), 400
    user = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email.strip().lower(),)).fetchone()
    if user is None or not check_password_hash(user["senha"], senha):
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401
    token = jwt.encode({
        "sub": str(user["id"]),
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=2)
    }, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")
    return jsonify({"mensagem": "Login realizado com sucesso.", "token": token,
                    "tipo": "Bearer", "expira_em": "2 horas"}), 200

@auth_bp.get("/perfil")
@token_required
def perfil():
    return jsonify(g.usuario), 200
