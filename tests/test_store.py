import tempfile
import unittest
from pathlib import Path

from farol.checks import ResultadoCheck
from farol.store import FarolStore


class StoreTest(unittest.TestCase):
    def test_registra_estado_atual(self):
        with tempfile.TemporaryDirectory() as temp:
            store = FarolStore(Path(temp) / "teste.sqlite3")
            servico_id = store.adicionar_servico("api", "localhost:8080", "tcp", "alta")
            store.registrar_check(servico_id, ResultadoCheck("api", "localhost:8080", "tcp", True, 12, "ok"))

            estado = store.estado_atual()

            self.assertEqual(len(estado), 1)
            self.assertEqual(estado[0]["nome"], "api")
            self.assertEqual(estado[0]["ok"], 1)
            self.assertEqual(estado[0]["latencia_ms"], 12)
            store.fechar()


if __name__ == "__main__":
    unittest.main()

