import json, secrets, sqlite3, webbrowser
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from contextlib import contextmanager
from modelo import padrao, calcular

PASTA=Path(__file__).resolve().parent
TOKEN=secrets.token_urlsafe(32)
@contextmanager
def conectar():
    db=sqlite3.connect(PASTA/'cenarios.sqlite3')
    try:
        db.execute('CREATE TABLE IF NOT EXISTS cenarios(nome TEXT PRIMARY KEY,dados TEXT NOT NULL)')
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

class Handler(BaseHTTPRequestHandler):
    def resposta(self,dados,status=200,tipo='application/json; charset=utf-8'):
        b=dados if isinstance(dados,bytes) else json.dumps(dados,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',tipo)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':self.resposta((PASTA/'index.html').read_text(encoding='utf-8').replace('__TOKEN__',TOKEN).encode(),tipo='text/html; charset=utf-8')
        elif self.path=='/api/padrao':self.resposta(padrao())
        elif self.path=='/guia':self.resposta((PASTA/'LEIA-ME.txt').read_bytes(),tipo='text/plain; charset=utf-8')
        elif self.path=='/api/cenarios':
            with conectar() as db:self.resposta([{'nome':n,'cenario':json.loads(d)} for n,d in db.execute('SELECT nome,dados FROM cenarios ORDER BY nome')])
        else:self.resposta({'erro':'Não encontrado'},404)
    def do_POST(self):
        if self.headers.get('X-DataMind-Token')!=TOKEN:self.resposta({'erro':'Reabra a página.'},403);return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=100000:raise ValueError('Solicitação inválida.')
            d=json.loads(self.rfile.read(size));c=d['cenario'];rs=calcular(c)
            if self.path=='/api/calcular':self.resposta(rs)
            elif self.path=='/api/salvar':
                nome=str(d['nome']).strip()
                if not nome or len(nome)>100:raise ValueError('Nome deve ter entre 1 e 100 caracteres.')
                with conectar() as db:
                    if db.execute('SELECT 1 FROM cenarios WHERE nome=?',(nome,)).fetchone() and not d.get('substituir'):
                        self.resposta({'erro':'Nome já existe.','existe':True},409);return
                    db.execute('INSERT OR REPLACE INTO cenarios VALUES (?,?)',(nome,json.dumps(c)))
                self.resposta({'ok':True})
            else:self.resposta({'erro':'Não encontrado'},404)
        except (ValueError,KeyError,TypeError,OverflowError) as e:self.resposta({'erro':str(e)},400)
        except sqlite3.Error:self.resposta({'erro':'Não foi possível acessar o banco. Confira a permissão de escrita da pasta.'},500)

if __name__=='__main__':
    import sys
    with conectar():pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    url=f'http://127.0.0.1:{server.server_port}'
    print(f'DataMind AI: {url}',flush=True)
    print('Mantenha esta janela aberta. Para encerrar: Ctrl+C.',flush=True)
    if '--no-browser' not in sys.argv:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
