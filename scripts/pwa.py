"""Ficheiros para abrir o site como app no telemóvel: manifest, service worker e ícones."""
from __future__ import annotations

import json
import struct
import zlib
from datetime import datetime
from pathlib import Path

from config import LISBOA

VERDE = (11, 107, 79)
BRANCO = (255, 255, 255)


def _png(lado: int) -> bytes:
    """Desenha o ícone (quadrado verde com uma linha branca a subir) e devolve os bytes PNG."""
    pontos = [(0.22, 0.66), (0.38, 0.47), (0.52, 0.58), (0.74, 0.30)]
    raio = 0.085
    linhas = []
    for y in range(lado):
        linha = bytearray([0])  # tipo de filtro PNG: nenhum
        py = (y + 0.5) / lado
        for x in range(lado):
            px = (x + 0.5) / lado
            dentro = False
            for cx, cy in pontos:
                if (px - cx) ** 2 + (py - cy) ** 2 <= raio * raio:
                    dentro = True
                    break
            if not dentro:
                for (x1, y1), (x2, y2) in zip(pontos, pontos[1:]):
                    dx, dy = x2 - x1, y2 - y1
                    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
                    cx, cy = x1 + t * dx, y1 + t * dy
                    if (px - cx) ** 2 + (py - cy) ** 2 <= raio * raio:
                        dentro = True
                        break
            linha += bytes(BRANCO if dentro else VERDE)
        linhas.append(bytes(linha))

    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados) & 0xFFFFFFFF)

    return (
        b"\x89PNG\r\n\x1a\n"
        + bloco(b"IHDR", struct.pack(">IIBBBBB", lado, lado, 8, 2, 0, 0, 0))
        + bloco(b"IDAT", zlib.compress(b"".join(linhas), 9))
        + bloco(b"IEND", b"")
    )


def _manifest() -> str:
    return json.dumps({
        "name": "Finanças do Dia",
        "short_name": "Finanças",
        "description": "Notícias de mercados, empresas, economia e mundo.",
        "lang": "pt-PT",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#f6f6f3",
        "theme_color": "#0b6b4f",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }, ensure_ascii=False, indent=1)


def _sw(versao: str) -> str:
    return (
        "const CACHE='financas-" + versao + "';\n"
        "self.addEventListener('install',function(e){e.waitUntil(caches.open(CACHE).then(function(c){return c.addAll(['./'])}).then(function(){return self.skipWaiting()}))});\n"
        "self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==CACHE}).map(function(k){return caches.delete(k)}))}).then(function(){return self.clients.claim()}))});\n"
        "self.addEventListener('fetch',function(e){var r=e.request;if(r.method!=='GET')return;var u=new URL(r.url);if(u.origin!==location.origin)return;"
        "e.respondWith(fetch(r).then(function(res){if(res&&res.ok){var copia=res.clone();caches.open(CACHE).then(function(c){c.put(r,copia)})}return res})"
        ".catch(function(){return caches.match(r).then(function(m){return m||caches.match('./')})}))});\n"
    )


def escrever_pwa(pasta: Path, agora: datetime) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    versao = agora.astimezone(LISBOA).strftime("%Y%m%d%H%M")
    (pasta / "manifest.json").write_text(_manifest(), encoding="utf-8")
    (pasta / "sw.js").write_text(_sw(versao), encoding="utf-8")
    for nome, lado in (("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180)):
        (pasta / nome).write_bytes(_png(lado))
