"""Rotas CRUD de autores.
Desenvolvido por: Gabriella Lima Mendes
"""
from flask import Blueprint, request, jsonify
from database import get_db

autores_bp = Blueprint("autores", __name__)

def validar_autor(data):
    nome = data.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        return None, "O campo 'nome' é obrigatório e deve ser texto."
    nacionalidade = data.get("nacionalidade")
    if nacionalidade is not None:
        if not isinstance(nacionalidade, str):
            return None, "O campo 'nacionalidade' deve ser texto."
        nacionalidade = nacionalidade.strip() or None
    return (nome.strip(), nacionalidade), None

@autores_bp.get("/autores")
def listar_autores():
    rows = get_db().execute("SELECT id, nome, nacionalidade FROM autores ORDER BY id").fetchall()
    return jsonify([dict(row) for row in rows]), 200

@autores_bp.get("/autores/<int:autor_id>")
def obter_autor(autor_id):
    row = get_db().execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?", (autor_id,)
    ).fetchone()
    if row is None:
        return jsonify({"erro": "Autor não encontrado."}), 404
    return jsonify(dict(row)), 200

@autores_bp.post("/autores")
def criar_autor():
    data = request.get_json(silent=True) or {}
    dados, erro = validar_autor(data)
    if erro:
        return jsonify({"erro": erro}), 400
    nome, nacionalidade = dados
    db = get_db()
    cursor = db.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (nome, nacionalidade)
    )
    db.commit()
    autor = db.execute("SELECT * FROM autores WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(dict(autor)), 201

@autores_bp.put("/autores/<int:autor_id>")
def atualizar_autor(autor_id):
    db = get_db()
    if db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        return jsonify({"erro": "Autor não encontrado."}), 404
    data = request.get_json(silent=True) or {}
    dados, erro = validar_autor(data)
    if erro:
        return jsonify({"erro": erro}), 400
    nome, nacionalidade = dados
    db.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, nacionalidade, autor_id)
    )
    db.commit()
    row = db.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    return jsonify(dict(row)), 200

@autores_bp.delete("/autores/<int:autor_id>")
def excluir_autor(autor_id):
    db = get_db()
    if db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        return jsonify({"erro": "Autor não encontrado."}), 404
    try:
        db.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        db.commit()
    except Exception:
        db.rollback()
        return jsonify({"erro": "Não é possível excluir: existem livros vinculados a este autor."}), 409
    return jsonify({"mensagem": "Autor excluído com sucesso."}), 200
