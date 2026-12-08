# API REST — Biblioteca

**Autora:** Gabriella Lima Mendes

API REST desenvolvida com Python, Flask e SQLite, organizada em módulos e Blueprints.

## 1. Requisitos
- Python 3.10 ou superior
- VS Code (ou outro editor)
- Postman ou Thunder Client

## 2. Abrir e executar
Abra a pasta `biblioteca_api` no VS Code e, no terminal, execute:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows CMD**
```cmd
.venv\Scripts\activate.bat
```

Instale as dependências e inicie:

```bash
pip install -r requirements.txt
python app.py
```

A API ficará disponível em `http://127.0.0.1:5000`. O arquivo `biblioteca.db` será criado automaticamente na primeira execução.

## 3. Criar administrador
Por segurança, o endpoint público `/cadastro` sempre cria usuário comum. Para criar a conta administradora inicial, com o servidor parado e o ambiente virtual ativado, execute:

```bash
flask --app app criar-admin
```

Informe nome, e-mail e senha quando solicitado. Depois inicie novamente com `python app.py`.

## 4. Autenticação
- `POST /cadastro`: cria usuário comum.
- `POST /login`: valida credenciais e retorna JWT.
- `GET /perfil`: exige cabeçalho `Authorization: Bearer SEU_TOKEN`.

O token expira em duas horas. Configure `JWT_SECRET_KEY` como variável de ambiente antes de usar fora de ambiente acadêmico.

## 5. Rotas

| Método | Endpoint | Acesso |
|---|---|---|
| GET | `/autores` | Público |
| GET | `/autores/<id>` | Público |
| POST | `/autores` | Público |
| PUT | `/autores/<id>` | Público |
| DELETE | `/autores/<id>` | Público |
| GET | `/livros` | Público |
| GET | `/livros/<id>` | Público |
| POST | `/livros` | Administrador |
| PUT | `/livros/<id>` | Administrador |
| DELETE | `/livros/<id>` | Administrador |
| POST | `/cadastro` | Público |
| POST | `/login` | Público |
| GET | `/perfil` | JWT válido |

O cadastro público não aceita o campo `perfil`: isso impede que alguém se torne administrador enviando esse valor no JSON.

## 6. Exemplos para Postman / Thunder Client

Use `http://127.0.0.1:5000` como base.

### 1. Cadastrar autor
`POST /autores` — Body → JSON:
```json
{"nome":"Machado de Assis","nacionalidade":"Brasileira"}
```
Esperado: `201 Created`.

### 2. Listar autores
`GET /autores` — esperado `200 OK`.

### 3. Consultar autor por ID
`GET /autores/1` — esperado `200 OK` se existir.

### 4. Atualizar autor
`PUT /autores/1`:
```json
{"nome":"Machado de Assis","nacionalidade":"Brasileira"}
```
Esperado: `200 OK`.

### 5. Excluir autor
`DELETE /autores/1` — esperado `200 OK` se não houver livros vinculados. Se houver, retorna `409 Conflict`.

### 6. Cadastrar livro relacionado a autor
Primeiro crie um administrador pelo comando da seção 3 e faça login em `POST /login`:
```json
{"email":"admin@biblioteca.com","senha":"sua-senha"}
```
Copie o token retornado. Em `POST /livros`, selecione Body → JSON e Authorization → Bearer Token:
```json
{"titulo":"Dom Casmurro","ano":1899,"autor_id":1}
```
Esperado: `201 Created`. O `autor_id` deve existir.

### 7. Consultar livros com autor
`GET /livros` — a resposta inclui `autor_nome` e `autor_nacionalidade`, obtidos com `JOIN`.

### 8. Atualizar livro
`PUT /livros/1`, com token de administrador:
```json
{"titulo":"Dom Casmurro — edição revisada","ano":1899,"autor_id":1}
```
Esperado: `200 OK`.

### 9. Excluir livro
`DELETE /livros/1`, com token de administrador — esperado `200 OK`.

### 10. Cadastrar usuário comum
`POST /cadastro`:
```json
{"nome":"Ana Souza","email":"ana@email.com","senha":"123456"}
```
Esperado: `201 Created`.

### 11. Login e obtenção do JWT
`POST /login`:
```json
{"email":"ana@email.com","senha":"123456"}
```
Esperado: `200 OK` com o campo `token`.

### 12. Acessar perfil com token válido
`GET /perfil` com `Authorization: Bearer TOKEN` — esperado `200 OK`.

### 13. Acessar perfil sem token
`GET /perfil` sem Authorization — esperado `401 Unauthorized`.

### 14. Tentar cadastrar livro como usuário comum
`POST /livros` com token da Ana — esperado `403 Forbidden`.

### 15. Cadastrar livro como administrador
`POST /livros` com token do administrador — esperado `201 Created`.

### 16. Consultar registro inexistente
`GET /autores/99999` ou `GET /livros/99999` — esperado `404 Not Found`.

## 7. Códigos HTTP utilizados
- `200`: consulta, atualização ou exclusão concluída.
- `201`: cadastro concluído.
- `400`: dados obrigatórios ausentes ou inválidos.
- `401`: token ausente/inválido/expirado ou credenciais incorretas.
- `403`: usuário autenticado sem permissão administrativa.
- `404`: registro ou rota não encontrado.
- `409`: conflito, como e-mail duplicado ou autor com livros vinculados.
- `405`: método não permitido.

## 8. Observações
- Senhas são armazenadas com `generate_password_hash()` e verificadas com `check_password_hash()`.
- Consultas SQL usam parâmetros para reduzir risco de SQL injection.
- Chaves estrangeiras estão habilitadas no SQLite.
- A exclusão de autor vinculado a livros é bloqueada para preservar a integridade referencial.
- As rotas de criação, atualização e exclusão de livros exigem perfil administrador; a listagem e consulta são públicas.
