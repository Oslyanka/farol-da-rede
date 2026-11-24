from __future__ import annotations

import socket
import time
import urllib.request
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse


@dataclass(frozen=True)
class ResultadoCheck:
    nome: str
    alvo: str
    tipo: str
    ok: bool
    latencia_ms: int
    detalhe: str


def checar_http(nome: str, alvo: str, timeout: float = 2.0) -> ResultadoCheck:
    inicio = time.perf_counter()
    try:
        req = urllib.request.Request(alvo, headers={"User-Agent": "farol-da-rede/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resposta:
            latencia = int((time.perf_counter() - inicio) * 1000)
            codigo = resposta.getcode()
            return ResultadoCheck(nome, alvo, "http", 200 <= codigo < 500, latencia, f"HTTP {codigo}")
    except HTTPError as exc:
        # o urllib trata 4xx e 5xx como erro, mas aqui 4xx quer dizer que o servico respondeu
        exc.close()
        latencia = int((time.perf_counter() - inicio) * 1000)
        return ResultadoCheck(nome, alvo, "http", exc.code < 500, latencia, f"HTTP {exc.code}")
    except (URLError, TimeoutError, ValueError) as exc:
        latencia = int((time.perf_counter() - inicio) * 1000)
        return ResultadoCheck(nome, alvo, "http", False, latencia, str(exc))


def checar_tcp(nome: str, alvo: str, timeout: float = 2.0) -> ResultadoCheck:
    inicio = time.perf_counter()
    try:
        host, porta = _separar_host_porta(alvo)
        with socket.create_connection((host, porta), timeout=timeout):
            latencia = int((time.perf_counter() - inicio) * 1000)
            return ResultadoCheck(nome, alvo, "tcp", True, latencia, "conexao aceita")
    except (OSError, ValueError) as exc:
        latencia = int((time.perf_counter() - inicio) * 1000)
        return ResultadoCheck(nome, alvo, "tcp", False, latencia, str(exc))


def checar_servico(nome: str, alvo: str, tipo: str, timeout: float = 2.0) -> ResultadoCheck:
    if tipo == "http":
        return checar_http(nome, alvo, timeout)
    if tipo == "tcp":
        return checar_tcp(nome, alvo, timeout)
    raise ValueError(f"tipo de check desconhecido: {tipo}")


def _separar_host_porta(alvo: str) -> tuple[str, int]:
    # deixei aceitar os dois formatos porque na pratica a gente digita dos dois jeitos
    texto = alvo if "://" in alvo else f"tcp://{alvo}"
    parsed = urlparse(texto)
    if not parsed.hostname or not parsed.port:
        raise ValueError("alvo TCP precisa estar no formato host:porta")
    return parsed.hostname, parsed.port
