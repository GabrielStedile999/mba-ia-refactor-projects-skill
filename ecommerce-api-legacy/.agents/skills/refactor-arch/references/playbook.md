# Playbook de transformação

Os trechos mostram o recorte da mudança. Adapte módulos, valores e tratamento de erro ao projeto. Confirme os casos de borda indicados, preservando o contrato já caracterizado.

## A01 · Limitar a saída e externalizar segredos

Antes
```python
app.config["SECRET_KEY"] = "exemplo"
return jsonify(vars(user))
```
Depois
```python
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
return jsonify(id=user.id, name=user.name)
```
Verifique também logs, erros e health. Substitua segredos já divulgados no provedor autorizado.

## A02 · Vincular dados no driver

Antes
```python
row = db.execute("SELECT id FROM users WHERE email='" + email + "'").fetchone()
```
Depois
```python
row = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
```
Mapeie nomes de coluna por lista permitida. Troque consoles SQL por operações fixas. Teste texto com apóstrofo.

## A03 · Desmembrar uma classe central

Antes
```js
class App {
  start() { this.createSchema(); this.registerRoutes(); }
  checkout(req, res) { this.store(this.charge(req.body)); res.end(); }
}
```
Depois
```js
const orders = makeOrders(db);
const checkout = makeCheckout(orders, gateway);
router.post('/checkout', checkoutController(checkout));
```
Componha fora do domínio. Teste pagamento com provedor falso.

## A04 · Proteger senha e sessão

Antes
```python
user.password = password
token = str(user.id)
```
Depois
```python
user.password = generate_password_hash(password)
if check_password_hash(user.password, presented):
    token = signer.dumps({"uid": user.id})
```
Configure segredo seguro. Verifique assinatura e validade com signer.loads(token, max_age=ttl). Planeje migração ou redefinição segura para dados antigos.

## A05 · Restringir ações privilegiadas

Antes
```js
router.delete('/accounts/:id', remove);
```
Depois
```js
router.delete('/accounts/:id', authenticate, requireAdmin, remove);
```
Teste credencial ausente, inválida e válida. Sem configuração de acesso, negue a ação.

## A06 · Isolar conexões

Antes
```python
connection = sqlite3.connect(path, check_same_thread=False)
```
Depois
```python
def connection():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
    return g.db

@app.teardown_appcontext
def close_db(error):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()
```
Confira que duas requisições não compartilham a transação.

## A07 · Extrair cálculo do transporte

Antes
```python
def report():
    values = db.execute("SELECT amount FROM orders").fetchall()
    return jsonify(total=sum(row[0] for row in values))
```
Depois
```python
def report():
    return jsonify(sales.summary())

def summary():
    return {"total": orders.sum_amounts()}
```
Coloque summary no serviço e a agregação no repositório. Teste sem servidor e inclua conjunto vazio.

## A08 · Tornar gravações indivisíveis

Antes
```python
orders.save(order)
db.commit()
stock.reserve(items)
```
Depois
```python
with db:
    db.execute("BEGIN IMMEDIATE")
    stock.reserve(db, items)
    orders.save(db, order)
```
Use transação do driver apropriado, sem commits internos. Lance exceção em caso de falha. Verifique rollback, restrições de exclusão e itens repetidos.

## A09 · Um ponto de tratamento

Antes
```js
if (err) return res.status(500).send(err.message);
```
Depois
```js
if (err) return next(err);
// Registrar após as rotas
app.use((err, req, res, next) => {
  if (res.headersSent) return next(err);
  res.status(err.status || 500).json({error: err.publicMessage || 'Erro interno'});
});
```
Somente erros de domínio confiáveis devem definir publicMessage. Verifique erros de JSON e rota inexistente.

## A10 · Preparar os dados em lote

Antes
```python
counts = [count_tasks(u.id) for u in users]
```
Depois
```sql
SELECT u.id, COUNT(t.id) AS total
FROM users u LEFT JOIN tasks t ON t.user_id = u.id GROUP BY u.id
```
Para coleções use pré-carga do ORM. Preserve pais sem filhos e previna somas duplicadas por joins.

## A11 · Reutilizar validação de entrada

Antes
```python
task.priority = int(payload["priority"])
```
Depois
```python
def priority(value):
    if type(value) is not int or not 1 <= value <= 5:
        raise InputError("Prioridade inválida")
    return value
```
No adaptador converta parâmetros textuais com tratamento de erro. Diferencie campo ausente, zero, falso e nulo.

## A12 · Atualizar APIs obsoletas

Antes
```python
user = User.query.get(key)
now = datetime.utcnow()
```
Depois
```python
user = db.session.get(User, key)
now = datetime.now(timezone.utc)
```
Para colunas UTC sem fuso, normalize explicitamente na fronteira da persistência. Em Node troque `new Buffer(text)` por `Buffer.from(text)`. Rode testes com avisos de depreciação habilitados.

## A13 · Nomear políticas

Antes
```python
discount = total * 0.05 if total > 5000 else 0
```
Depois
```python
BULK_THRESHOLD, BULK_RATE = 5000, 0.05
discount = total * BULK_RATE if total > BULK_THRESHOLD else 0
```
Teste abaixo, exatamente no limite e acima.

## A14 · Traduzir nomes na fronteira

Antes
```js
let e = req.body.eml;
let unusedTotal = 0;
```
Depois
```js
const {eml: email} = req.body;
```
Mantenha o campo público. Remova sobras somente após conferir referências e exports.

## A15 · Expressar um predicado único

Antes
```python
if task.due and task.due < now:
    if task.status not in CLOSED:
        return True
return False
```
Depois
```python
return task.due is not None and task.due < now and task.status not in CLOSED
```
Teste sem prazo, prazo igual ao instante atual e tarefas finalizadas.
