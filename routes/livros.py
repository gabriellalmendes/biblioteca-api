"""Rotas CRUD de livros e relacionamento com autores.
Desenvolvido por: Gabriella Lima Mendes
"""
from flask import Blueprint, request, jsonify
from database import get_db
from routes.auth import token_required, admin_required

livros_bp = Blueprint("livros", __name__)

CONSULTA = """
SELECT l.id, l.titulo, l.ano, l.autor_id,
       a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
FROM livros l JOIN autores a ON a.id = l.autor_id
"""

def validar_livro(data):
    titulo = data.get("titulo")
    autor_id = data.get("autor_id")
    if not isinstance(titulo, str) or not titulo.strip():
        return None, "O campo 'titulo' é obrigatório e deve ser texto."
    try:
        autor_id = int(autor_id)
        if autor_id <= 0:
            raise ValueError()
    except (TypeError, ValueError):
        return None, "O campo 'autor_id' deve ser um identificador válido."
    ano = data.get("ano")
    if ano is not None and (isinstance(ano, bool) or not isinstance(ano, int)):
        return None, "O campo 'ano' deve ser um número inteiro."
    return (titulo.strip(), autor_id, ano), None

@livros_bp.get("/livros")
def listar_livros():
    rows = get_db().execute(CONSULTA + " ORDER BY l.id").fetchall()
    return jsonify([dict(row) for row in rows]), 200

@livros_bp.get("/livros/<int:livro_id>")
def obter_livro(livro_id):
    row = get_db().execute(CONSULTA + " WHERE l.id = ?", (livro_id,)).fetchone()
    if row is None:
        return jsonify({"erro": "Livro não encontrado."}), 404
    return jsonify(dict(row)), 200

@livros_bp.post("/livros")
@token_required
@admin_required
def criar_livro():
    data = request.get_json(silent=True) or {}
    dados, erro = validar_livro(data)
    if erro:
        return jsonify({"erro": erro}), 400
    titulo, autor_id, ano = dados
    db = get_db()
    if db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        return jsonify({"erro": "O autor informado não existe."}), 404
    cursor = db.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (titulo, ano, autor_id)
    )
    db.commit()
    row = db.execute(CONSULTA + " WHERE l.id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201

@livros_bp.put("/livros/<int:livro_id>")
@token_required
@admin_required
def atualizar_livro(livro_id):
    db = get_db()
    if db.execute("SELECT id FROM livros WHERE id = ?", (livro_id,)).fetchone() is None:
        return jsonify({"erro": "Livro não encontrado."}), 404
    data = request.get_json(silent=True) or {}
    dados, erro = validar_livro(data)
    if erro:
        return jsonify({"erro": erro}), 400
    titulo, autor_id, ano = dados
    if db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        return jsonify({"erro": "O autor informado não existe."}), 404
    db.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (titulo, ano, autor_id, livro_id)
    )
    db.commit()
    row = db.execute(CONSULTA + " WHERE l.id = ?", (livro_id,)).fetchone()
    return jsonify(dict(row)), 200

@livros_bp.delete("/livros/<int:livro_id>")
@token_required
@admin_required
def excluir_livro(livro_id):
    db = get_db()
    if db.execute("SELECT id FROM livros WHERE id = ?", (livro_id,)).fetchone() is None:
        return jsonify({"erro": "Livro não encontrado."}), 404
    db.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    db.commit()
    return jsonify({"mensagem": "Livro excluído com sucesso."}), 200
