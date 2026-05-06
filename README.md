# farol-da-rede

um painelzinho web pra acompanhar servicos de homelab.

a ideia e ser simples de rodar e facil de entender: ele guarda servicos em SQLite, faz checks HTTP/TCP, mostra o status numa interface leve e deixa um historico basico das verificacoes.

## o que tem aqui

- servidor web usando so biblioteca padrao do Python
- banco SQLite local
- checks HTTP e TCP com timeout
- historico de verificacoes
- interface sem build step e sem dependencia de frontend
- testes unitarios para as partes que nao dependem de rede real

## requisitos

- Python 3.11 ou mais novo
- acesso as portas/URLs que voce quiser monitorar
- nenhum pacote externo

## como funciona

os servicos ficam salvos em SQLite com nome, alvo, tipo de check e criticidade. quando voce acessa `/check`, o app percorre os servicos cadastrados e executa uma verificacao HTTP ou TCP com timeout.

cada resultado vira uma linha de historico no banco. a pagina inicial busca o check mais recente de cada servico e monta uma tabela com status, latencia e detalhe do erro ou sucesso. a interface e gerada pelo proprio servidor, sem JavaScript e sem build de frontend.

## rodando

```bash
python -m farol.app
```

abre em:

```text
http://localhost:8080
```

## populando com exemplos

```bash
python -m farol.seed
```

## testes

```bash
python -m unittest discover -s tests
```

## notas

eu curto Linux, FOSS e homelab, entao esse aqui saiu bem natural. e um jeito de ter um monitor simples sem puxar uma stack enorme pra descobrir se uma porta respondeu ou nao.
