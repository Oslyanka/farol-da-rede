from __future__ import annotations

import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .checks import checar_servico
from .store import FarolStore

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "farol.sqlite3"


class FarolHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/static/style.css":
            self._responder_css()
            return
        if self.path == "/check":
            self._rodar_checks()
            self._redirect("/")
            return
        self._responder_html()

    def _responder_html(self) -> None:
        store = FarolStore(DB)
        servicos = store.estado_atual()
        store.fechar()

        linhas = "\n".join(_linha_servico(s) for s in servicos) or "<p>sem servicos ainda.</p>"
        corpo = f"""<!doctype html>
<html lang="pt-br">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="/static/style.css">
  <title>farol-da-rede</title>
</head>
<body>
  <div id="wrapper">
    <header>
      <div id="externos"><a href="/check">rodar checks</a><a href="/">atualizar</a></div>
      <div id="headerflex">
        <div>
          <h1>farol-da-rede</h1>
          <nav><a href="/">painel</a><a href="/check">verificar agora</a></nav>
        </div>
        <pre id="sinal">[ ok ]</pre>
      </div>
    </header>
    <main>
      <aside>
        <h4>notas</h4>
        <p>feito pra rodar em uma maquina pequena e mostrar o basico sem firula.</p>
      </aside>
      <section>
        <h2>servicos</h2>
        <table>
          <thead><tr><th>nome</th><th>tipo</th><th>alvo</th><th>status</th><th>latencia</th><th>detalhe</th></tr></thead>
          <tbody>{linhas}</tbody>
        </table>
      </section>
    </main>
    <footer>sem javascript, sem build, sem drama.</footer>
  </div>
</body>
</html>"""
        self._responder(200, corpo.encode("utf-8"), "text/html; charset=utf-8")

    def _rodar_checks(self) -> None:
        store = FarolStore(DB)
        for servico in store.listar_servicos():
            resultado = checar_servico(servico.nome, servico.alvo, servico.tipo)
            store.registrar_check(servico.id, resultado)
        store.fechar()

    def _responder_css(self) -> None:
        css = (BASE / "static" / "style.css").read_bytes()
        self._responder(200, css, "text/css; charset=utf-8")

    def _redirect(self, destino: str) -> None:
        self.send_response(302)
        self.send_header("Location", destino)
        self.end_headers()

    def _responder(self, status: int, corpo: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)


def _linha_servico(servico: dict[str, object]) -> str:
    ok = servico.get("ok")
    classe = "desconhecido" if ok is None else ("ok" if ok else "falha")
    status = "sem check" if ok is None else ("online" if ok else "falha")
    latencia = "-" if servico.get("latencia_ms") is None else f"{servico['latencia_ms']}ms"
    return (
        "<tr>"
        f"<td>{html.escape(str(servico['nome']))}</td>"
        f"<td>{html.escape(str(servico['tipo']))}</td>"
        f"<td><code>{html.escape(str(servico['alvo']))}</code></td>"
        f"<td class='{classe}'>{status}</td>"
        f"<td>{latencia}</td>"
        f"<td>{html.escape(str(servico.get('detalhe') or '-'))}</td>"
        "</tr>"
    )


def main() -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", 8080), FarolHandler)
    print("farol-da-rede em http://127.0.0.1:8080")
    servidor.serve_forever()


if __name__ == "__main__":
    main()

