# RunMaraton

Juiz online para os problemas das maratonas de programação do IFSP / INTERIF.
Os participantes escolhem uma prova, abrem um problema com o enunciado em PDF,
escrevem a solução em C, C++ ou Python em um editor integrado e submetem. O
servidor compila, executa a submissão contra os casos de teste e retorna o
veredito.

## Sumário

- [Funcionalidades](#funcionalidades)
- [Arquitetura](#arquitetura)
- [Stack](#stack)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Execução local](#execução-local)
- [Variáveis de ambiente](#variáveis-de-ambiente)
- [Deploy no Render](#deploy-no-render)
- [Importação de problemas](#importação-de-problemas)
- [Vereditos](#vereditos)

## Funcionalidades

- Autenticação de usuários com acompanhamento de problemas resolvidos.
- Listagem de provas (Fase Local e Fase Final) e seus problemas.
- Editor de código integrado (Monaco) com suporte a C, C++ e Python.
- Execução das submissões contra os casos de teste com limites de tempo,
  memória e tamanho de saída.
- Console de resultado que indica o caso de teste exato em que a submissão
  falhou, com a comparação entre a saída obtida e a esperada.
- Importação de problemas a partir de arquivos ZIP (rota administrativa).

## Arquitetura

O fluxo de uma submissão:

1. O cliente envia `POST /submit` com código, linguagem e identificador do
   problema.
2. `src/compile_submission.py` grava e compila o código em `submissions/`.
3. `src/runSubmissions.py` lê `limits.json` do problema e executa a solução
   contra cada caso de teste, em ordem.
4. O executor específico de plataforma (`src/compareWin.py` no Windows,
   `src/compareLin.py` em Linux) aplica os limites e compara a saída.
5. A execução para no primeiro caso que falha e retorna o veredito, o número do
   caso e o total de casos.
6. `app.py` traduz o resultado em JSON e o front-end exibe no console.

## Stack

- Backend: Flask e SQLAlchemy.
- Banco de dados: PostgreSQL em produção; SQLite como alternativa local.
- Front-end: Jinja2, Tailwind (via CDN) e CSS próprio em
  `src/static/css/app.css`, com layout base compartilhado em
  `src/templates/base.html`.
- Editor: Monaco Editor.
- Execução das submissões: `gcc`, `g++` e `python3` disponíveis no ambiente.
- Servidor de produção: Gunicorn.

## Estrutura do projeto

```
.
├── app.py                      # Rotas Flask e tradução dos vereditos
├── dockerfile                  # Imagem de produção (gunicorn + toolchain)
├── docker-compose.yml          # Ambiente local com PostgreSQL
├── render.yaml                 # Blueprint de deploy no Render
├── requirements.txt
├── problems/                   # Casos de teste e limites por problema
├── submissions/                # Área de trabalho em runtime (efêmera)
└── src/
    ├── models.py               # Configuração do banco e modelos
    ├── runSubmissions.py       # Orquestra a execução dos casos de teste
    ├── compile_submission.py   # Compila a submissão
    ├── compareWin.py           # Executor e comparador (Windows)
    ├── compareLin.py           # Executor e comparador (Linux)
    ├── support/                # Leitura de metadados dos problemas
    ├── static/
    │   ├── css/app.css
    │   ├── favicon.svg
    │   └── *.pdf               # Enunciados dos problemas
    └── templates/
        ├── base.html           # Layout base
        ├── login.html
        ├── createUser.html
        ├── index.html          # Lista de provas e problemas
        ├── problem.html        # Editor, enunciado e console de resultado
        ├── details.html        # Comparação completa de saídas
        └── carregar.html       # Importador de problemas
```

## Execução local

### Com Docker Compose

Sobe a aplicação e um PostgreSQL já configurados.

```bash
docker-compose up --build
```

A aplicação fica disponível em `http://localhost:5000`.

### Sem Docker

Requer `gcc`, `g++` e `python3` no PATH para compilar e executar as submissões.

```bash
python -m venv venv
# Windows:        venv\Scripts\activate
# Linux / macOS:  source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Sem a variável `DATABASE_URL`, a aplicação usa um banco SQLite local
(`sqlite:///maraton.db`).

## Variáveis de ambiente

| Variável       | Obrigatória | Descrição                                                                 |
| -------------- | ----------- | ------------------------------------------------------------------------- |
| `DATABASE_URL` | Não         | URL do banco. Se ausente, usa SQLite local. URLs `postgres://` são normalizadas para `postgresql://`. |
| `PORT`         | Não         | Porta de escuta. Padrão `5000`. Em produção é definida pela plataforma.   |

## Deploy no Render

O repositório inclui um blueprint em [`render.yaml`](./render.yaml) configurado
para SQLite com disco persistente.

Passos:

1. Faça push do repositório para o GitHub.
2. No Render, selecione **New** e depois **Blueprint**, apontando para o
   repositório.
3. O Render provisiona o serviço web a partir do `dockerfile` e monta o disco
   persistente em `/data`, onde o banco SQLite é gravado.

Observações:

- O serviço roda em Docker porque o juiz precisa de `gcc`, `g++` e `python3`
  em tempo de execução.
- Disco persistente é um recurso de plano pago. No plano gratuito, remova a
  seção `disk` do `render.yaml`; nesse caso os dados são reiniciados a cada novo
  deploy, pois o sistema de arquivos do contêiner é efêmero.
- Os enunciados e casos de teste versionados no repositório acompanham a imagem.
  Problemas importados em tempo de execução não persistem sem disco.

## Importação de problemas

A rota `POST /import-problems` (acessível pela interface em `/upload`, restrita
ao usuário administrador) recebe um arquivo ZIP e cria a estrutura em
`problems/` e os PDFs em `src/static/`. O formato esperado do pacote está
documentado na própria página de importação.

## Vereditos

| Veredito              | Significado                                               |
| --------------------- | --------------------------------------------------------- |
| `ACCEPTED`            | A solução passou em todos os casos de teste.              |
| `WRONG_ANSWER`        | A saída difere da esperada.                               |
| `PRESENTATION_ERROR`  | Conteúdo correto, mas formatação diferente.               |
| `COMPILATION_ERROR`   | O código não compilou.                                    |
| `RUNTIME_ERROR`       | O programa falhou durante a execução.                     |
| `TIME_LIMIT_EXCEEDED` | A execução ultrapassou o limite de tempo.                 |
| `MEMORY_LIMIT`        | A execução ultrapassou o limite de memória.               |
| `INTERNAL_ERROR`      | Falha interna do juiz.                                    |

Nas submissões que executam os casos de teste, a resposta inclui o número do
caso em que a solução parou e o total de casos do problema.
