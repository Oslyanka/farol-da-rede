from __future__ import annotations

from pathlib import Path

from .store import FarolStore


def main() -> None:
    db = Path(__file__).resolve().parent.parent / "farol.sqlite3"
    store = FarolStore(db)
    if store.listar_servicos():
        print("ja existem servicos cadastrados")
        return
    store.adicionar_servico("site local", "http://localhost:8080", "http", "baixa")
    store.adicionar_servico("ssh do servidor", "localhost:22", "tcp", "alta")
    store.adicionar_servico("dns local", "localhost:53", "tcp", "media")
    store.fechar()
    print("servicos de exemplo criados")


if __name__ == "__main__":
    main()

