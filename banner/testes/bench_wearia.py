"""Benchmark da WearIA: validação (Top-1/Top-5) e tempo de resposta.

Roda o pipeline real do backend (YOLOv8n + KMeans + CLIP + ranking híbrido)
sobre o catálogo padrão de 33 produtos. Executar a partir da raiz do projeto:
    HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python <este arquivo> <saida.json>
"""
import json
import random
import re
import statistics
import sys
import time
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

ROOT = Path.cwd()
OUT = Path(sys.argv[1])

# Catálogo padrão do frontend (js/produtos.js)
js = (ROOT / "js/produtos.js").read_text(encoding="utf-8")
block = js[js.index("PRODUTOS_PADRAO"):]
block = block[: block.index("];")]
products = []
for obj in re.findall(r"\{(.*?)\n        \}", block, flags=re.S):
    def field(name):
        m = re.search(name + r":\s*'([^']*)'", obj)
        return m.group(1) if m else ""
    pid = int(re.search(r"id:\s*(\d+)", obj).group(1))
    preco = float(re.search(r"preco:\s*([\d.]+)", obj).group(1))
    products.append({
        "id": pid, "nome": field("nome"), "categoria": field("categoria"),
        "cor": field("cor"), "hex_color": field("hex_color"),
        "imagem": field("imagem"), "preco": preco, "esporte": field("esporte"),
    })
products = [p for p in products if p["imagem"]]
print("produtos com foto:", len(products), flush=True)

t0 = time.perf_counter()
from backend.services import recommendation_service as rs  # noqa: E402
from backend.services.clip_service import clip_service  # noqa: E402
from backend.services.yolo_service import yolo_service  # noqa: E402

t_import = time.perf_counter() - t0

t0 = time.perf_counter()
rs.index_products_from_frontend(products)
t_index = time.perf_counter() - t0
print(f"indexação: {t_index:.1f}s (inclui carga dos modelos)", flush=True)

rng = random.Random(42)


def simulate_customer_photo(img: Image.Image) -> Image.Image:
    """Foto 'de cliente' simulada: recorte, giro, luz, espelho e JPEG."""
    w, h = img.size
    s = rng.uniform(0.80, 0.92)
    cw, ch = int(w * s), int(h * s)
    x, y = rng.randint(0, w - cw), rng.randint(0, h - ch)
    img = img.crop((x, y, x + cw, y + ch))
    img = img.rotate(rng.uniform(-8, 8), resample=Image.BICUBIC, expand=False, fillcolor=(235, 235, 235))
    img = ImageEnhance.Brightness(img).enhance(rng.uniform(0.8, 1.2))
    img = ImageEnhance.Contrast(img).enhance(rng.uniform(0.85, 1.15))
    if rng.random() < 0.5:
        img = ImageOps.mirror(img)
    img.thumbnail((640, 640))
    buf = BytesIO()
    img.save(buf, "JPEG", quality=60)
    return Image.open(BytesIO(buf.getvalue())).convert("RGB")


def run(scenario, transform):
    rows = []
    for p in products:
        img = Image.open(ROOT / p["imagem"]).convert("RGB")
        q = transform(img)
        t = time.perf_counter()
        res = rs.search_by_image(q, category=None, top_k=5)
        dt = (time.perf_counter() - t) * 1000
        ids = [r.id for r in res["products"]]
        cats = [r.category for r in res["products"]]
        rows.append({
            "id": p["id"], "categoria": p["categoria"], "ms": round(dt, 1),
            "top1": ids[:1] == [p["id"]], "top5": p["id"] in ids,
            "cat_detectada_ok": res["detected_category"] == p["categoria"],
            "top1_mesma_categoria": cats[:1] == [p["categoria"]],
            "top5_mesma_categoria": sum(c == p["categoria"] for c in cats),
        })
    n = len(rows)
    ms = [r["ms"] for r in rows]
    summary = {
        "cenario": scenario, "n": n,
        "top1_pct": round(100 * sum(r["top1"] for r in rows) / n, 1),
        "top5_pct": round(100 * sum(r["top5"] for r in rows) / n, 1),
        "categoria_detectada_pct": round(100 * sum(r["cat_detectada_ok"] for r in rows) / n, 1),
        "top1_mesma_categoria_pct": round(100 * sum(r["top1_mesma_categoria"] for r in rows) / n, 1),
        "top5_mesma_categoria_media": round(sum(r["top5_mesma_categoria"] for r in rows) / n, 2),
        "ms_media": round(statistics.mean(ms), 1),
        "ms_mediana": round(statistics.median(ms), 1),
        "ms_p95": round(sorted(ms)[max(0, int(round(0.95 * n)) - 1)], 1),
        "ms_min": min(ms), "ms_max": max(ms),
    }
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    return summary, rows


# aquecimento (primeira inferência após carga)
_w = Image.open(ROOT / products[0]["imagem"]).convert("RGB")
t = time.perf_counter(); rs.search_by_image(_w); t_warm = (time.perf_counter() - t) * 1000

s1, r1 = run("foto_do_catalogo", lambda im: im)
s2, r2 = run("foto_cliente_simulada", simulate_customer_photo)

import platform  # noqa: E402
import torch  # noqa: E402

OUT.write_text(json.dumps({
    "maquina": {"cpu": "Apple M1", "ram_gb": 8, "device": clip_service._device,
                "torch": torch.__version__, "python": platform.python_version()},
    "indexacao_s": round(t_index, 1), "import_s": round(t_import, 1),
    "primeira_busca_ms": round(t_warm, 1),
    "resumos": [s1, s2], "linhas": {"catalogo": r1, "simulada": r2},
}, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", OUT)
