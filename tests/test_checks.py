import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from farol.checks import checar_http, checar_tcp


class _Handler(BaseHTTPRequestHandler):
    # devolve o codigo pedido no caminho: /404 responde 404
    def do_GET(self):
        self.send_response(int(self.path.strip("/")))
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


class ChecarHttpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = HTTPServer(("127.0.0.1", 0), _Handler)
        cls.url = f"http://127.0.0.1:{cls.servidor.server_port}"
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def checar(self, codigo):
        return checar_http("teste", f"{self.url}/{codigo}")

    def test_200_fica_online(self):
        self.assertTrue(self.checar(200).ok)

    def test_4xx_fica_online(self):
        for codigo in (401, 404):
            with self.subTest(codigo=codigo):
                resultado = self.checar(codigo)
                self.assertTrue(resultado.ok)
                self.assertEqual(resultado.detalhe, f"HTTP {codigo}")

    def test_5xx_vira_falha(self):
        resultado = self.checar(503)
        self.assertFalse(resultado.ok)
        self.assertEqual(resultado.detalhe, "HTTP 503")


class ChecarTcpTest(unittest.TestCase):
    def test_alvo_invalido_vira_falha(self):
        for alvo in ("localhost", "localhost:abc", "localhost:99999"):
            with self.subTest(alvo=alvo):
                resultado = checar_tcp("teste", alvo)
                self.assertFalse(resultado.ok)
                self.assertTrue(resultado.detalhe)


if __name__ == "__main__":
    unittest.main()
