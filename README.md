<h1 align="center">
  <br>
  👕 Tech Wear
  <br>
</h1>

<p align="center">
  <b>E-commerce de roupas esportivas com busca visual inteligente por IA</b><br>
  Projeto A3 — Matemática Computacional Aplicada · USJT
</p>

<p align="center">
  <img src="https://img.shields.io/badge/HTML5-E34F26?style=flat&logo=html5&logoColor=white" />
  <img src="https://img.shields.io/badge/CSS3-1572B6?style=flat&logo=css3&logoColor=white" />
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black" />
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/YOLO-00FFFF?style=flat&logo=yolo&logoColor=black" />
  <img src="https://img.shields.io/badge/CLIP-412991?style=flat&logo=openai&logoColor=white" />
</p>

---

## 📋 Sobre o Projeto

O **Tech Wear** é uma plataforma completa de e-commerce especializada em vestuário esportivo. O sistema integra um frontend web responsivo a um backend de inteligência artificial, permitindo ao usuário encontrar produtos por **busca visual** — basta fotografar qualquer peça de roupa para receber recomendações de produtos similares do catálogo.

### ✨ Destaques

- 🔍 **WearIA** — busca visual com YOLO + CLIP + extração de cor (KMeans)
- 🛒 Catálogo com filtros por categoria, esporte, preço e busca textual
- 💳 Fluxo completo de compra: carrinho → frete → pagamento → nota fiscal
- 📦 Cálculo de frete baseado na tabela ANTT com decomposição de impostos (ICMS, PIS, COFINS)
- 📊 Dashboard gerencial com previsão de vendas por regressão linear e controle de estoque
- 🔐 Autenticação de usuários e painel administrativo

---

## 🗂️ Estrutura do Projeto

```
Projeto USJT/
│
├── index.html            # Página inicial (hero + destaques)
├── markets.html          # Catálogo de produtos com filtros
├── wallet.html           # Carrinho de compras
├── frete.html            # Cálculo de frete por CEP
├── pagamento.html        # Seleção de método de pagamento
├── nota-fiscal.html      # Nota fiscal eletrônica
├── login.html            # Autenticação e registro
├── admin.html            # Painel administrativo (CRUD de produtos)
├── settings.html         # Perfil e configurações do usuário
├── dashboard.html        # Dashboard com KPIs e previsão de vendas
├── wearia.html           # Busca visual inteligente (WearIA)
│
├── css/                  # Estilos CSS globais e por página
├── img/produtos/         # Fotos do catálogo padrão (créditos em CREDITOS.md)
├── js/
│   ├── produtos.js       # API global window.TechWear (cópia local em localStorage)
│   ├── catalogo-db.js    # Catálogo no PostgreSQL via /api/produtos
│   └── wearia.js         # Integração com o backend de IA (usa /api no mesmo servidor)
│
├── database/             # Schema PostgreSQL (01), procedures (02) e dados iniciais (03)
│
└── backend/              # API Python (FastAPI)
    ├── main.py           # Entrada: API + entrega do frontend
    ├── db.py             # Conexão PostgreSQL; aplica database/01 e 02 a cada boot
    ├── auth.py           # Login do admin (ADMIN_PASSWORD) para alterar o catálogo
    ├── routes/
    │   ├── image_search.py   # Busca visual
    │   ├── produtos.py       # Catálogo (CRUD)
    │   └── pedidos.py        # Checkout → pedidos, itens, pagamento e entrega
    ├── services/
    │   ├── yolo_service.py   # Detecção de roupas (YOLOv8)
    │   ├── clip_service.py   # Embeddings visuais (CLIP)
    │   ├── color_service.py  # Cor dominante (KMeans)
    │   └── recommendation_service.py  # Ranking híbrido
    ├── models/
    │   └── product.py    # Schemas Pydantic
    └── requirements.txt
```

---

## 🚀 Como Rodar

Um único servidor FastAPI entrega o site (HTML/CSS/JS) **e** a API de busca visual na mesma porta.

### Pré-requisitos

- [Python 3.10–3.12](https://www.python.org/) (PyTorch 2.4 ainda não suporta 3.13)
- Navegador moderno (Chrome, Firefox ou Edge)

### Local

```bash
# Na raiz do projeto — cria o .venv na primeira vez e sobe o servidor
sh backend/run.sh
```

Ou manualmente:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --port 8000
```

- Site: `http://localhost:8000`
- Documentação interativa da API: `http://localhost:8000/docs`

**Acesso administrativo:** as alterações de catálogo na API exigem uma senha forte definida pelo responsável no servidor (`ADMIN_PASSWORD`) e uma chave própria (`SECRET_KEY`). Não há senha padrão publicada; não compartilhe credenciais no repositório.

**Testando a WearIA:** o catálogo padrão tem 33 produtos com foto (em `img/produtos/`). Envie uma foto de roupa e escolha o **Tipo de peça** para orientar o recorte, especialmente quando a imagem mostra mais de uma peça. Mesmo a mesma foto do catálogo pode não retornar em 1º lugar: a categoria detectada é uma sugestão e o ranking combina similaridade visual e cor.

> Na primeira busca visual, os modelos YOLOv8n-seg e CLIP precisam estar disponíveis (~600 MB). A busca visual real exige o backend FastAPI; sem ele, a página usa uma busca local simplificada.

### Demo para a apresentação

Acesse a demo em **[projeto-a3-production.up.railway.app](https://projeto-a3-production.up.railway.app/)**. Em 26/11/2026, a página e o endpoint `/api/health` responderam com sucesso. Antes da apresentação, valide também uma busca por imagem.

### Deploy na Railway

O repositório já tem `Dockerfile` e `railway.json`:

1. Na Railway: **New Project → Deploy from GitHub repo** e selecione este repositório.
2. A Railway detecta o `Dockerfile`, faz o build (PyTorch CPU + modelos já baixados) e usa a variável `PORT` automaticamente.
3. Em **Settings → Networking**, clique em **Generate Domain**.
4. Adicione um **PostgreSQL** ao projeto e, nas variáveis do serviço do site, defina:
   - `DATABASE_URL` = `${{Postgres.DATABASE_URL}}`
   - `ADMIN_PASSWORD` = senha pedida pelo painel Admin ao salvar produtos
   - `SECRET_KEY` = texto aleatório longo (assina o token do admin)
5. Rode `database/03_seed.sql` uma vez para carregar o catálogo inicial. Tabelas e procedures são criadas sozinhas no boot.

Health check: `GET /api/health`. Recomenda-se pelo menos **2 GB de RAM** no serviço (YOLO + CLIP carregados em memória).

Ou pela CLI: `railway init` e depois `railway up`.

---

## 🔌 Endpoints da API

| Método | Rota | Descrição |
|--------|------|-----------|
| `GET` | `/api/health` | Health check |
| `GET` | `/` | Frontend (`index.html`) |
| `POST` | `/api/search-by-image` | Busca produtos por imagem (multipart) |
| `POST` | `/api/index-products` | Indexa catálogo do frontend com embeddings |
| `GET` | `/api/produtos` | Catálogo ativo (formato do frontend) |
| `POST` | `/api/produtos` | Cria produto (admin) |
| `PUT` | `/api/produtos/{id}` | Edita produto (admin) |
| `DELETE` | `/api/produtos/{id}` | Desativa produto, mantendo o histórico de pedidos (admin) |
| `POST` | `/api/admin/login` | Troca `ADMIN_PASSWORD` por um token válido por 12 h |
| `POST` | `/api/pedidos` | Grava pedido, itens, pagamento e entrega numa transação |

---

## 🧮 Modelos Matemáticos Utilizados

| Módulo | Modelo | Fórmula |
|--------|--------|---------|
| **Frete** | Equação 1.º grau multiplicativa | `Frete = d × R$ 3,8866/km` |
| **Frete** | Fórmula de tempo (cinemática) | `t = (d × k_rota) ÷ (v × f_horário)` |
| **Frete** | Score de prioridade | `Sp = urgência × 0,6 + densidade × 0,4` |
| **Dashboard** | Regressão linear (MQO) | `ŷ = m·x + b` |
| **Dashboard** | Coeficiente R² | `R² = 1 − SS_res/SS_tot` |
| **Estoque** | Velocidade de venda | `t_ruptura = estoque ÷ (vel_30 ÷ 30)` |
| **WearIA** | Ranking híbrido | `score = 0,7 × sim_CLIP + 0,3 × sim_cor` |
| **WearIA** | Similaridade de cor | `sim_cor = 0,6 × sim_matiz + 0,4 × (1 − ΔE₂₀₀₀ / 50)` |

---

## 🛠️ Tecnologias

### Frontend
| Tecnologia | Uso |
|---|---|
| HTML5 + CSS3 | Estrutura e estilização responsiva |
| JavaScript ES5/ES6 | Lógica, DOM, fetch API e localStorage |
| Material Symbols Outlined | Ícones vetoriais |
| Instrument Sans (Google Fonts) | Tipografia |
| Chart.js | Gráficos do dashboard |

### Backend
| Tecnologia | Versão | Uso |
|---|---|---|
| Python | 3.11 | Linguagem principal |
| FastAPI | 0.115 | Framework da API REST |
| Uvicorn | 0.30 | Servidor ASGI |
| YOLOv8n-seg (Ultralytics) | 8.2 | Detecção e silhueta da pessoa (remove o fundo antes de medir a cor) |
| CLIP (Hugging Face) | clip-vit-base-patch32 | Embeddings visuais e semânticos |
| scikit-learn | 1.5 | KMeans para extração de cor dominante |
| PyTorch | 2.4 | Framework de deep learning |
| Pillow | 10.4 | Manipulação de imagens |

---

## 💾 Persistência de Dados

O catálogo e os pedidos enviados com sucesso pela API são persistidos no **PostgreSQL** (`database/01_schema.sql`). O navegador também mantém cópias e, no fluxo atual, os dados da conta do cliente e da sessão ficam somente no `localStorage`; a autenticação de cliente não está integrada às tabelas de usuários do banco. Se a API/banco estiver indisponível, o checkout demonstra o fluxo localmente, sem persistir o pedido no servidor.

| Chave | Conteúdo |
|---|---|
| `tw_produtos` | Cópia local do catálogo; a fonte oficial é `/api/produtos` quando o servidor está disponível |
| `tw_produtos_backup` | Catálogo editado neste navegador antes do banco (o Admin oferece publicar) |
| `tw_carrinho` | Itens do carrinho no navegador |
| `tw_usuarios` | Contas de cliente usadas pelo login local do frontend; não são sincronizadas com o banco |
| `tw_sessao` | Sessão do cliente no navegador |
| `tw_pedidos` | Cópia local do histórico; pedidos aceitos pela API também são gravados no PostgreSQL |
| `tw_perfil_<id>` | Perfil de cliente no navegador |
| `tw_dados_versao` | `servidor` quando o catálogo veio do banco; senão, versão do catálogo padrão |

### Escopo dos testes de segurança

Os registros em `banner/testes/` são verificações locais do projeto, não uma auditoria independente. O roteiro de pentest cobre 31 casos de autenticação/autorização, SQL injection, acesso a arquivos, upload e cabeçalhos/CORS; não representa cobertura exaustiva do OWASP nem teste de infraestrutura. No relatório local de 13/11/2026, o Bandit apontou 4 itens (1 alto e 3 médios) e o `pip-audit` encontrou vulnerabilidades em 5 dependências. Esses resultados podem mudar com as versões; rode as verificações novamente antes de publicar.

O alerta alto B324 do Bandit aponta o SHA-1 usado em `backend/services/recommendation_service.py` para gerar uma chave do cache de embeddings a partir da imagem e da categoria. Essa chave não é usada para autenticação ou proteção de senhas; ainda assim, colisões poderiam fazer entradas diferentes compartilharem um resultado do cache. O alerta não foi corrigido nem os testes de segurança refeitos.

---

## 📄 Documentação

A documentação técnica completa em formato **ABNT** está disponível em:  
📎 [`Documentacao_TechWear_ABNT.docx`](./Documentacao_TechWear_ABNT.docx)

---

## 👥 Participantes

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/ArthurMedinaDev">
        <img src="https://github.com/ArthurMedinaDev.png" width="100px;" alt="Arthur"/><br>
        <sub><b>Arthur Medina</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/carloshenriquess23">
        <img src="https://github.com/carloshenriquess23.png" width="100px;" alt="Carlos"/><br>
        <sub><b>Carlos Henrique</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/Lucas14almeida">
        <img src="https://github.com/Lucas14almeida.png" width="100px;" alt="Lucas"/><br>
        <sub><b>Lucas Almeida</b></sub>
      </a>
    </td>
  </tr>
  <tr>
    <td align="center">
      <a href="https://github.com/ThiagoCruz00">
        <img src="https://github.com/ThiagoCruz00.png" width="100px;" alt="Thiago"/><br>
        <sub><b>Thiago Cruz</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/tteuwm">
        <img src="https://github.com/tteuwm.png" width="100px;" alt="Matheus"/><br>
        <sub><b>Matheus</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/victorcajaiba1">
        <img src="https://github.com/victorcajaiba1.png" width="100px;" alt="Victor"/><br>
        <sub><b>Victor Cajaiba</b></sub>
      </a>
    </td>
  </tr>
</table>

Desenvolvido como Projeto A3 para a disciplina de **Matemática Computacional Aplicada** da **Universidade São Judas Tadeu (USJT)**.

---

<p align="center">
  Feito com ❤️ pela equipe Tech Wear · 2026
</p>
