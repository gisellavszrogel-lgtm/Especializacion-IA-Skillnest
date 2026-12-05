"""Cliente HTTP externo que ejecuta la tabla de casos contra el servicio en marcha."""

import sys
import httpx2
from casos import CASOS, ejecutar_caso


def ejecutar_suite(base_url: str) -> tuple[int, int]:
    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado, cuerpo = ejecutar_caso(cliente, caso)
            veredicto = "PASA" if ok else "FALLA"
            print(
                f"[{veredicto}] {caso['id']} ({caso['metodo']} {caso['ruta']}): "
                f"esperado {caso['estado']}, obtenido {estado}"
            )
            if ok:
                cumplidos += 1
            else:
                print(f"       Detalle: {cuerpo[:120]}")
    return cumplidos, len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        cumplidos, total = ejecutar_suite(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    print(f"\nResumen: {cumplidos} de {total} casos cumplidos")
    sys.exit(0 if cumplidos == total else 1)
