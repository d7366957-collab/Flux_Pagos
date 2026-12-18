# Flux Feed Bot

Bot en Python que consulta eventos `Transfer` de USDT (BEP-20) en BNB Smart Chain y publica notificaciones de retiros e inversiones en un canal de Telegram usando una cola secuencial persistente de nombres sin duplicados.

## Instalación local / VPS

```bash
git clone <tu-repo> flux-feed
cd flux-feed
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
