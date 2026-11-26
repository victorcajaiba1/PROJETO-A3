"""Teste de estresse do TechWear (servidor local, 1 processo uvicorn, PostgreSQL local).

Usuários virtuais fazem requisições sem pausa durante um tempo fixo.
Uso: python stress_test.py http://127.0.0.1:8020 <foto.jpg> <saida.json>
"""
import asyncio
import json
import statistics
import sys
import time

import httpx

BASE, FOTO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FOTO_BYTES = open(FOTO, "rb").read()


def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(p / 100 * len(v))) - 1)] if v else 0


async def carga(nome, metodo, url, usuarios, segundos=None, total=None, **kw):
    lat, erros, feitos = [], 0, 0
    fim = time.perf_counter() + (segundos or 1e9)
    lock = asyncio.Lock()

    async def usuario(cli):
        nonlocal erros, feitos
        while time.perf_counter() < fim:
            async with lock:
                if total is not None and feitos >= total:
                    return
                feitos += 1
            t = time.perf_counter()
            try:
                r = await cli.request(metodo, url)
                ok = r.status_code < 400
            except Exception:
                ok = False
            lat.append((time.perf_counter() - t) * 1000)
            if not ok:
                erros += 1

    lim = httpx.Limits(max_connections=usuarios, max_keepalive_connections=usuarios)
    async with httpx.AsyncClient(base_url=BASE, timeout=120, limits=lim) as cli:
        t0 = time.perf_counter()
        await asyncio.gather(*[usuario(cli) for _ in range(usuarios)])
        dur = time.perf_counter() - t0
    n = len(lat)
    r = {"cenario": nome, "usuarios": usuarios, "requisicoes": n, "duracao_s": round(dur, 1),
         "req_por_s": round(n / dur, 1), "ms_mediana": round(statistics.median(lat), 1),
         "ms_p95": round(pct(lat, 95), 1), "ms_max": round(max(lat), 1),
         "erros_pct": round(100 * erros / n, 2) if n else 0}
    print(json.dumps(r, ensure_ascii=False), flush=True)
    return r


async def main():
    res = []
    for u in (10, 50, 100, 200):
        res.append(await carga("GET /api/produtos (catálogo no PostgreSQL)", "GET", "/api/produtos", u, segundos=15))
    res.append(await carga("GET /index.html (página estática)", "GET", "/index.html", 100, segundos=15))

    # WearIA: indexa o catálogo e faz buscas reais com a mesma foto
    async with httpx.AsyncClient(base_url=BASE, timeout=300) as cli:
        prods = (await cli.get("/api/produtos")).json()
        await cli.post("/api/index-products", json=prods)
        await cli.post("/api/search-by-image", files={"file": ("f.jpg", FOTO_BYTES, "image/jpeg")})  # aquece

    async def busca(nome, usuarios, total):
        lat, erros = [], 0
        fila = asyncio.Queue()
        for _ in range(total):
            fila.put_nowait(1)

        async def usuario(cli):
            nonlocal erros
            while not fila.empty():
                fila.get_nowait()
                t = time.perf_counter()
                r = await cli.post("/api/search-by-image", files={"file": ("f.jpg", FOTO_BYTES, "image/jpeg")})
                lat.append((time.perf_counter() - t) * 1000)
                erros += r.status_code >= 400

        async with httpx.AsyncClient(base_url=BASE, timeout=300) as cli:
            t0 = time.perf_counter()
            await asyncio.gather(*[usuario(cli) for _ in range(usuarios)])
            dur = time.perf_counter() - t0
        r = {"cenario": nome, "usuarios": usuarios, "requisicoes": len(lat), "duracao_s": round(dur, 1),
             "req_por_s": round(len(lat) / dur, 2), "ms_mediana": round(statistics.median(lat), 1),
             "ms_p95": round(pct(lat, 95), 1), "ms_max": round(max(lat), 1), "erros_pct": round(100 * erros / len(lat), 2)}
        print(json.dumps(r, ensure_ascii=False), flush=True)
        return r

    for u in (1, 5, 10):
        res.append(await busca("POST /api/search-by-image (WearIA)", u, 30))
    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)


asyncio.run(main())
