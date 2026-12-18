import asyncio
import json
import os
import random
import re
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from web3 import Web3

try:
    from web3.middleware import ExtraDataToPOAMiddleware as poa_middleware
except ImportError:
    from web3.middleware import geth_poa_middleware as poa_middleware

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
CHANNEL_ID = os.getenv("CHANNEL_ID", "").strip()
RPC_URL = os.getenv("RPC_URL", "https://bsc-dataseed.binance.org/").strip()

# Intervalos (segundos)
INTERVALO_RETIROS = int(os.getenv("INTERVALO_RETIROS", str(1 * 60)))
INTERVALO_INVERSIONES = int(os.getenv("INTERVALO_INVERSIONES", str(1 * 60)))

# Rangos de montos (USDT BEP-20)
MIN_RETIRO = float(os.getenv("MIN_RETIRO", "3.0"))
MAX_RETIRO = float(os.getenv("MAX_RETIRO", "20.0"))
MIN_INVERSION = float(os.getenv("MIN_INVERSION", "7.0"))
MAX_INVERSION = float(os.getenv("MAX_INVERSION", "35.0"))

BLOQUES_A_REVISAR = int(os.getenv("BLOQUES_A_REVISAR", "20"))

# Boton inline
URL_BOTON = os.getenv("URL_BOTON", "https://t.me/flux_ia_bot").strip()
TEXTO_BOTON = os.getenv("TEXTO_BOTON", "Flux⚡️").strip()

USDT_BEP20 = Web3.to_checksum_address("0x55d398326f99059fF775485246999027B3197955")

TRANSFER_ABI = [
    {
        "anonymous": False,
        "inputs": [
            {"indexed": True, "name": "from", "type": "address"},
            {"indexed": True, "name": "to", "type": "address"},
            {"indexed": False, "name": "value", "type": "uint256"},
        ],
        "name": "Transfer",
        "type": "event",
    }
]

NOMBRES_TELEGRAM_RAW = [
    # 1-50
    "Marcus Vance", "Elena Rostova", "Liam O'Connor", "Sofia Mendoza", "Dmitry Volkov",
    "Chloe Bennett", "Mateo Silva", "Amina Haddad", "Kenji Takahashi", "Nadia Kowalski",
    "Lucas Moreau", "Priya Nair", "Oliver Grant", "Valentina Cruz", "Anastasia Petrova",
    "Youssef Mansour", "Hannah Lindqvist", "Diego Herrera", "Mei-Ling Zhou", "Rohan Kulkarni",
    "Clara Esposito", "Tariq Al-Mansoor", "Freja Nielsen", "Sebastián Rojas", "Ksenia Orlova",
    "Jules Beaumont", "Zuri Okafor", "Nikolai Sokolov", "Camila Navarro", "Eren Demir",
    "Grace Gallagher", "Thiago Almeida", "Svetlana Morozova", "Bram van Dijk", "Amara Mensah",
    "Rafael Costa", "Lukas Weber", "Chiara Conti", "Omar Farooq", "Maja Lindholm",
    "Joaquín Paredes", "Yulia Gromova", "Finn Kavanagh", "Inés Delgado", "Min-Jun Park",
    "Audrey Dupont", "Arjun Mehta", "Beatriz Moura", "Kirill Lebedev", "Nora Solberg",
    # 51-100
    "danny", "katerina.v", "ElPatron", "momo", "ViktorK",
    "Lola", "tristan", "Zara", "Beto", "velvet",
    "pavlik", "Solange", "cody", "Aurelia", "tomasz",
    "Kiki", "henrik", "Paloma", "yusuf", "Marisol",
    "denis", "Clover", "gaspard", "Rina", "mikhail",
    "Nati", "hugo", "Samira", "otto", "Dulce",
    "sergei", "Talia", "cedric", "Farah", "janusz",
    "Chucho", "Astrid", "bailey", "Leila", "alexei",
    "Pepa", "darius", "Selene", "kieran", "Miriam",
    "boris", "Rocío", "enrique", "Sora", "graham",
    # 101-150
    "crypto_owl", "MarketPulse", "nightshift", "BlueChip", "chartroom",
    "AlphaWolf", "quiet_tape", "LedgerMind", "sideways", "GoldenHour",
    "margincall", "NovaDesk", "coldwallet", "PaperHands", "SpotOn",
    "lowkey_fx", "PeakFlow", "whalewatch", "DeskZero", "flashbid",
    "orderbook", "EchoTrade", "deep_pool", "SignalBox", "minted",
    "basecamp", "TickRate", "darkhorse", "Liquidity", "vortex",
    "slippage", "NorthStar", "macro_view", "HighWater", "gridbot",
    "zero_fee", "VaultKey", "swing_set", "BlockLine", "driftwood",
    "open_close", "PrimeTime", "hashrate", "Backtest", "cloudnine",
    "spread_it", "Ironclad", "fastlane", "tokenomics", "canyon",
    # 151-200
    "Alex ⚡️", "Marina 🌊", "Дмитрий", "Sofia ✨", "Carlos 🔥",
    "Елена 💎", "Kenji 🍜", "Lucía 🌸", "Maxime 🍷", "Артём",
    "Fatima 🌙", "Mateo ⚽️", "Настя ❄️", "Leo 🎧", "Chloé 🥐",
    "Рафаэль", "Maya ☀️", "Tariq 🕌", "Valentina 🦋", "Олег 🐻",
    "Giulia 🍕", "Samuel 🚀", "Вика 💫", "Diego 🎸", "Amina 🌿",
    "Иван", "Nora 📚", "Lucas 🏄", "Ксения 🥂", "Rohan 🏏",
    "Camila 🌺", "Никита", "Hannah ☕️", "Thiago 🌴", "Даша 🍓",
    "Enzo 🏎", "Zara 👑", "Павел", "Inés 💃", "Omar 🏜",
    "Света", "Jonas 🌲", "Mía 🎀", "Егор", "Freja 🦢",
    "Bruno 🥊", "Алина 🌷", "Kieran 🍀", "Paloma 🕊", "Роман",
    # 201-250
    "el_negro", "RedVelvet", "santiago", "ChicaRara", "vadimka",
    "PatoLucas", "MoonChild", "guille", "LaFlaca", "kostya",
    "DonRamon", "Blueberry", "javier", "TigreSur", "anya",
    "ElChino", "Starlight", "marta", "GatoNegro", "tolya",
    "Capi", "Honeydew", "andres", "Perla", "roma",
    "ElGordo", "SilverFox", "paula", "ReyMago", "lyuba",
    "Tito", "Peaches", "fernando", "Chispa", "grisha",
    "Monito", "Daydream", "carolina", "LoboGris", "veronika",
    "ChicoFresa", "Cloudy", "esteban", "Estrella", "sasha",
    "Pancho", "Velcro", "natalia", "Solitario", "marina",
    # 251-300
    "0xKaito", "vibe_check", "Haruto", "carmen_ok", "Bozhidar",
    "lil_momo", "Zeynep", "fede_cba", "Marek", "sunflower",
    "Dragan", "tomas_uy", "Aoi", "camilo", "Yannick",
    "bella_ciao", "Hector", "rachel", "Koji", "valeria",
    "Stjepan", "nico_pe", "Sumi", "agustin", "László",
    "pao_mx", "Davor", "jesse", "Hanae", "lautaro",
    "Radek", "sofia_cl", "Joon", "tomas", "Blerim",
    "dani_ar", "Natsuki", "mateusz", "Iliana", "facundo",
    "Goran", "valen_co", "Yuna", "bruno", "Miroslav",
    "florencia", "Tae", "rodrigo", "Zofia", "emiliano",
]

EMOJI_RE = re.compile(r"[^\w\s.@_-]+", flags=re.UNICODE)


def normalizar_clave_nombre(nombre: str) -> str:
    limpio = EMOJI_RE.sub("", nombre).strip().lower()
    limpio = re.sub(r"\s+", " ", limpio)
    return limpio or nombre.strip().lower()


def construir_lista_nombres(raw_names: list[str]) -> list[str]:
    vistos: set[str] = set()
    resultado: list[str] = []
    for item in raw_names:
        limpio = " ".join(item.strip().split())
        if not limpio:
            continue
        clave = normalizar_clave_nombre(limpio)
        if clave in vistos:
            continue
        vistos.add(clave)
        resultado.append(limpio)
    return resultado


NOMBRES_TELEGRAM = construir_lista_nombres(NOMBRES_TELEGRAM_RAW)

ARCHIVO_PUBLICADOS = Path("publicados.json")
ARCHIVO_ESTADO = Path("estado_nombres.json")
LOCK_ENVIO = asyncio.Lock()


def escribir_json_atomico(ruta: Path, payload: object) -> None:
    tmp = ruta.with_suffix(ruta.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(ruta)


def cargar_publicados() -> set[str]:
    if not ARCHIVO_PUBLICADOS.exists():
        return set()
    try:
        data = json.loads(ARCHIVO_PUBLICADOS.read_text(encoding="utf-8"))
        return set(data) if isinstance(data, list) else set()
    except Exception:
        return set()


def guardar_publicados(hashes: set[str]) -> None:
    lista = list(hashes)[-5000:]
    escribir_json_atomico(ARCHIVO_PUBLICADOS, lista)


def cargar_indice_nombre(total: int) -> int:
    if total <= 0 or not ARCHIVO_ESTADO.exists():
        return 0
    try:
        data = json.loads(ARCHIVO_ESTADO.read_text(encoding="utf-8"))
        idx = int(data.get("indice", 0))
        return idx % total
    except Exception:
        return 0


def guardar_indice_nombre(indice: int, total: int) -> None:
    if total <= 0:
        return
    escribir_json_atomico(ARCHIVO_ESTADO, {"indice": indice % total, "total": total})


def formatear_fecha(timestamp: int) -> str:
    dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    meses_ingles = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    mes = meses_ingles[dt.month - 1]
    return f"{mes} {dt.day:02d}, {dt.year} at {dt.strftime('%H:%M')} UTC"


def obtener_logs_transfer(contract, from_block: int, to_block: int):
    try:
        return list(contract.events.Transfer.get_logs(from_block=from_block, to_block=to_block))
    except TypeError:
        return list(contract.events.Transfer.get_logs(fromBlock=from_block, toBlock=to_block))


def buscar_operacion(w3: Web3, publicados: set[str], tipo: str):
    contract = w3.eth.contract(address=USDT_BEP20, abi=TRANSFER_ABI)
    latest_block = w3.eth.block_number
    ventanas = [
        BLOQUES_A_REVISAR,
        max(BLOQUES_A_REVISAR * 5, 100),
        max(BLOQUES_A_REVISAR * 25, 500),
        2000,
    ]

    if tipo == "inversion":
        titulo = "🏦 <b>Flux⚡️ — New Investment</b> 📥"
        etiqueta = "Investment Amount"
        min_monto, max_monto = MIN_INVERSION, MAX_INVERSION
    else:
        titulo = "Flux⚡️ — 🎉 Withdrawal Sent 🎉"
        etiqueta = "Withdrawal Amount"
        min_monto, max_monto = MIN_RETIRO, MAX_RETIRO

    try:
        todos_los_logs = []
        vistos_en_ronda = set()

        for ventana in ventanas:
            from_block = max(0, latest_block - ventana)
            logs = obtener_logs_transfer(contract, from_block, latest_block)
            if not logs:
                continue

            for ev in logs:
                tx_hash = ev["transactionHash"].hex()
                if not tx_hash.startswith("0x"):
                    tx_hash = "0x" + tx_hash
                if tx_hash not in vistos_en_ronda:
                    vistos_en_ronda.add(tx_hash)
                    todos_los_logs.append((tx_hash, ev))

            candidatos = [(tx_hash, ev) for tx_hash, ev in todos_los_logs if tx_hash not in publicados]
            random.shuffle(candidatos)

            for tx_hash, ev in candidatos:
                monto_raw = ev["args"]["value"] / (10 ** 18)
                monto_redondeado = round(float(monto_raw), 2)
                if min_monto <= monto_redondeado <= max_monto:
                    monto_texto = f"{monto_redondeado:.2f}"
                    block = w3.eth.get_block(ev["blockNumber"])
                    fecha_str = formatear_fecha(block["timestamp"])
                    mensaje = (
                        f"{titulo}\n\n"
                        f"👤 <b>User:</b> {{nombre_actual}}\n\n"
                        f"💸 <b>{etiqueta}:</b> {monto_texto} USDT/BEP20\n\n"
                        f"📅 <b>Date:</b> {fecha_str}\n\n"
                        f"🔗 <a href='https://bscscan.com/tx/{tx_hash}'>View on BscScan</a>"
                    )
                    return tx_hash, mensaje

        # Fallback 1: cualquier TX no publicada de las encontradas
        no_publicados = [(tx_hash, ev) for tx_hash, ev in todos_los_logs if tx_hash not in publicados]
        if no_publicados:
            tx_hash, ev = random.choice(no_publicados)
            monto_raw = ev["args"]["value"] / (10 ** 18)
            monto_texto = f"{round(float(monto_raw), 2):.2f}"
            block = w3.eth.get_block(ev["blockNumber"])
            fecha_str = formatear_fecha(block["timestamp"])
            mensaje = (
                f"{titulo}\n\n"
                f"👤 <b>User:</b> {{nombre_actual}}\n\n"
                f"💸 <b>{etiqueta}:</b> {monto_texto} USDT/BEP20\n\n"
                f"📅 <b>Date:</b> {fecha_str}\n\n"
                f"🔗 <a href='https://bscscan.com/tx/{tx_hash}'>View on BscScan</a>"
            )
            return tx_hash, mensaje

        # Fallback 2: si todas ya estaban publicadas, toma una TX real de la última ventana
        if todos_los_logs:
            tx_hash, ev = random.choice(todos_los_logs)
            monto_raw = ev["args"]["value"] / (10 ** 18)
            monto_texto = f"{round(float(monto_raw), 2):.2f}"
            block = w3.eth.get_block(ev["blockNumber"])
            fecha_str = formatear_fecha(block["timestamp"])
            mensaje = (
                f"{titulo}\n\n"
                f"👤 <b>User:</b> {{nombre_actual}}\n\n"
                f"💸 <b>{etiqueta}:</b> {monto_texto} USDT/BEP20\n\n"
                f"📅 <b>Date:</b> {fecha_str}\n\n"
                f"🔗 <a href='https://bscscan.com/tx/{tx_hash}'>View on BscScan</a>"
            )
            return tx_hash, mensaje

    except Exception as e:
        print(f"[WARNING] Error en busqueda ({tipo}): {e}")
        return None, None

    return None, None


async def enviar_mensaje(
    bot: Bot,
    tx_hash: str,
    mensaje_template: str,
    publicados: set[str],
    estado: dict[str, int],
):
    total = len(NOMBRES_TELEGRAM)
    async with LOCK_ENVIO:
        indice_nombre = estado["indice"] % total
        nombre_actual = NOMBRES_TELEGRAM[indice_nombre]
        mensaje_final = mensaje_template.replace("{nombre_actual}", nombre_actual)

        teclado = InlineKeyboardMarkup([
            [InlineKeyboardButton(text=TEXTO_BOTON, url=URL_BOTON)]
        ])

        await bot.send_message(
            chat_id=CHANNEL_ID,
            text=mensaje_final,
            reply_markup=teclado,
            parse_mode="HTML",
            disable_web_page_preview=True,
        )

        publicados.add(tx_hash)
        guardar_publicados(publicados)

        estado["indice"] = (indice_nombre + 1) % total
        guardar_indice_nombre(estado["indice"], total)

        print(f"[OK] Publicado TX {tx_hash} | Usuario #{indice_nombre}/{total}: {nombre_actual}")


async def ciclo_retiros(bot: Bot, w3: Web3, publicados: set[str], estado: dict[str, int]):
    print(f"🤖 Ciclo de Retiros iniciado. Intervalo: {INTERVALO_RETIROS}s.")
    while True:
        try:
            tx_hash, mensaje = await asyncio.to_thread(buscar_operacion, w3, publicados, "retiro")
            if tx_hash:
                await enviar_mensaje(bot, tx_hash, mensaje, publicados, estado)
            else:
                print(f"[INFO] No se encontro TX de retiro ({MIN_RETIRO}-{MAX_RETIRO} USDT).")
        except Exception as e:
            print(f"[ERROR] Fallo en ciclo de retiros: {e}")

        await asyncio.sleep(INTERVALO_RETIROS)


async def ciclo_inversiones(bot: Bot, w3: Web3, publicados: set[str], estado: dict[str, int]):
    print(f"🤖 Ciclo de Inversiones iniciado. Intervalo: {INTERVALO_INVERSIONES}s.")
    while True:
        try:
            tx_hash, mensaje = await asyncio.to_thread(buscar_operacion, w3, publicados, "inversion")
            if tx_hash:
                await enviar_mensaje(bot, tx_hash, mensaje, publicados, estado)
            else:
                print(f"[INFO] No se encontro TX de inversion ({MIN_INVERSION}-{MAX_INVERSION} USDT).")
        except Exception as e:
            print(f"[ERROR] Fallo en ciclo de inversiones: {e}")

        await asyncio.sleep(INTERVALO_INVERSIONES)


async def main():
    if not BOT_TOKEN or not CHANNEL_ID:
        raise ValueError("Faltan BOT_TOKEN o CHANNEL_ID en el archivo .env")

    if not NOMBRES_TELEGRAM:
        raise ValueError("La lista de nombres esta vacia")

    w3 = Web3(Web3.HTTPProvider(RPC_URL, request_kwargs={"timeout": 20}))
    w3.middleware_onion.inject(poa_middleware, layer=0)

    if not w3.is_connected():
        raise ConnectionError(f"No se pudo conectar al RPC: {RPC_URL}")

    bot = Bot(token=BOT_TOKEN)
    publicados = cargar_publicados()
    estado = {"indice": cargar_indice_nombre(len(NOMBRES_TELEGRAM))}

    print("========================================")
    print("   BOT FLUX⚡️ INICIADO CON EXITO")
    print(f"   Nombres activos (sin duplicados): {len(NOMBRES_TELEGRAM)}")
    print(f"   Indice inicial: {estado['indice']}")
    print("========================================")

    await asyncio.gather(
        ciclo_retiros(bot, w3, publicados, estado),
        ciclo_inversiones(bot, w3, publicados, estado),
    )


if __name__ == "__main__":
    asyncio.run(main())
