from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from .checks import ResultadoCheck


@dataclass(frozen=True)
class Servico:
    id: int
    nome: str
    alvo: str
    tipo: str
    criticidade: str


class FarolStore:
    def __init__(self, caminho: str | Path = "farol.sqlite3") -> None:
        self.caminho = Path(caminho)
        self.conexao = sqlite3.connect(self.caminho)
        self.conexao.row_factory = sqlite3.Row
        self.criar_schema()

    def criar_schema(self) -> None:
        self.conexao.executescript(
            """
            create table if not exists servicos (
                id integer primary key autoincrement,
                nome text not null,
                alvo text not null,
                tipo text not null check (tipo in ('http', 'tcp')),
                criticidade text not null default 'media'
            );

            create table if not exists checks (
                id integer primary key autoincrement,
                servico_id integer not null references servicos(id),
                ok integer not null,
                latencia_ms integer not null,
                detalhe text not null,
                criado_em datetime not null default current_timestamp
            );
            """
        )
        self.conexao.commit()

    def adicionar_servico(self, nome: str, alvo: str, tipo: str, criticidade: str = "media") -> int:
        cursor = self.conexao.execute(
            "insert into servicos (nome, alvo, tipo, criticidade) values (?, ?, ?, ?)",
            (nome, alvo, tipo, criticidade),
        )
        self.conexao.commit()
        return int(cursor.lastrowid)

    def listar_servicos(self) -> list[Servico]:
        linhas = self.conexao.execute("select * from servicos order by nome").fetchall()
        return [Servico(**dict(linha)) for linha in linhas]

    def registrar_check(self, servico_id: int, resultado: ResultadoCheck) -> None:
        self.conexao.execute(
            "insert into checks (servico_id, ok, latencia_ms, detalhe) values (?, ?, ?, ?)",
            (servico_id, int(resultado.ok), resultado.latencia_ms, resultado.detalhe),
        )
        self.conexao.commit()

    def estado_atual(self) -> list[dict[str, object]]:
        # assim a tela mostra so o ultimo estado, sem perder o historico no banco
        linhas = self.conexao.execute(
            """
            select s.*, c.ok, c.latencia_ms, c.detalhe, c.criado_em
            from servicos s
            left join checks c on c.id = (
                select id from checks
                where servico_id = s.id
                order by criado_em desc, id desc
                limit 1
            )
            order by s.nome
            """
        ).fetchall()
        return [dict(linha) for linha in linhas]

    def fechar(self) -> None:
        self.conexao.close()
