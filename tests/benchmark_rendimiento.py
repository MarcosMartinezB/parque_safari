"""
Script reproducible de pruebas de rendimiento y concurrencia (Escenarios PR-01 a PR-05).
Mide tiempos medios, p95, máximo y tasa de error HTTP sobre el servidor local Django/MySQL.

Uso:
  1. Levantar servidor local: python manage.py runserver 127.0.0.1:8000 --noreload
  2. Ejecutar benchmark:   python tests/benchmark_rendimiento.py
"""
import os
import sys
import json
import time
import statistics
import urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from django.test import Client
from usuarios.models import Usuario


def _hit_http(url):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            code = resp.status
            _ = resp.read()
        return (time.perf_counter() - t0) * 1000.0, code
    except Exception:
        return (time.perf_counter() - t0) * 1000.0, 500


def run_concurrent_http(scenario_id, n_users, url):
    with ThreadPoolExecutor(max_workers=n_users) as pool:
        results = list(pool.map(lambda _: _hit_http(url), range(n_users)))
    times = [t for t, _ in results]
    ok = sum(1 for _, code in results if 200 <= code < 400)
    p95 = sorted(times)[max(0, int(len(times) * 0.95) - 1)]
    return {
        "id": scenario_id,
        "users": n_users,
        "avg_ms": round(statistics.mean(times), 1),
        "p95_ms": round(p95, 1),
        "max_ms": round(max(times), 1),
        "ok": ok,
        "total": n_users,
        "err_pct": round((1 - ok / n_users) * 100, 2),
    }


def run_concurrent_authenticated(scenario_id, n_users, user_obj, path):
    def worker(_):
        client = Client()
        client.force_login(user_obj)
        t0 = time.perf_counter()
        resp = client.get(path)
        return (time.perf_counter() - t0) * 1000.0, resp.status_code

    with ThreadPoolExecutor(max_workers=min(n_users, 10)) as pool:
        results = list(pool.map(worker, range(n_users)))
    times = [t for t, _ in results]
    ok = sum(1 for _, code in results if 200 <= code < 400)
    p95 = sorted(times)[max(0, int(len(times) * 0.95) - 1)]
    return {
        "id": scenario_id,
        "users": n_users,
        "avg_ms": round(statistics.mean(times), 1),
        "p95_ms": round(p95, 1),
        "max_ms": round(max(times), 1),
        "ok": ok,
        "total": n_users,
        "err_pct": round((1 - ok / n_users) * 100, 2),
    }


def main():
    cajero = Usuario.objects.get(username="cajero1")
    cocinero = Usuario.objects.get(username="cocinero1")
    resultados = {
        "PR-01": run_concurrent_http("PR-01", 10, "http://127.0.0.1:8000/login/"),
        "PR-02": run_concurrent_authenticated("PR-02", 10, cajero, "/pos/"),
        "PR-03": run_concurrent_authenticated("PR-03", 5, cajero, "/caja/"),
        "PR-04": run_concurrent_authenticated("PR-04", 10, cocinero, "/cocina/api/pedidos/"),
        "PR-05": run_concurrent_http("PR-05", 20, "http://127.0.0.1:8000/login/"),
    }
    print(json.dumps(resultados, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
