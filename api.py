#para rodar primeiro digita no terminal fastapi dev e depois executa python3 client.py

from fastapi import FastAPI, status, Response, Request
from logging import getLogger, StreamHandler, FileHandler, Formatter, DEBUG

from time import sleep, perf_counter    #perf_counter para medir o tempo gasto em cada requisição
from random import randint

from threading import Lock


API = FastAPI()

PRODUTOS = {
    "NVIDIA RTX 4090": {"categoria": "GPU", "preco": 12500.00},
    "Intel Core i9-14900K": {"categoria": "CPU", "preco": 4200.00},
    "AMD Ryzen 7 7800X3D": {"categoria": "CPU", "preco": 2800.00},
    "ASUS ROG Strix Z790-E": {"categoria": "Placa-mãe", "preco": 3500.00},
    "Corsair Vengeance RGB 32GB DDR5": {"categoria": "RAM", "preco": 1100.00},
    "Samsung 990 Pro 2TB NVMe": {"categoria": "Armazenamento", "preco": 1400.00},
    "Corsair RM1000x 1000W": {"categoria": "Fonte", "preco": 1200.00},
    "Lian Li PC-O11 Dynamic": {"categoria": "Gabinete", "preco": 1300.00},
    "NZXT Kraken Elite 360": {"categoria": "Cooler", "preco": 1800.00},
    "Logitech G Pro X Superlight": {"categoria": "Periférico", "preco": 800.00},
    "Razer BlackWidow V4 Pro": {"categoria": "Periférico", "preco": 1500.00},
    "Seagate IronWolf 8TB HDD": {"categoria": "Armazenamento", "preco": 1200.00},
    "Gigabyte B650 AORUS Elite": {"categoria": "Placa-mãe", "preco": 1800.00},
    "Noctua NH-D15": {"categoria": "Cooler", "preco": 750.00},
    "Crucial P3 1TB M.2": {"categoria": "Armazenamento", "preco": 450.00},
    "Kingston FURY Beast 16GB DDR4": {"categoria": "RAM", "preco": 350.00},
    "EVGA SuperNOVA 750 G6": {"categoria": "Fonte", "preco": 850.00},
    "AMD Radeon RX 7900 XTX": {"categoria": "GPU", "preco": 7200.00},
    "MSI MAG B550 Tomahawk": {"categoria": "Placa-mãe", "preco": 1100.00},
    "Western Digital Black 4TB": {"categoria": "Armazenamento", "preco": 900.00},
    "Arctic MX-6 (Pasta Térmica)": {"categoria": "Acessório", "preco": 60.00},
    "Be Quiet! Silent Wings 4": {"categoria": "Cooler", "preco": 180.00},
    "TP-Link Archer TX3000E Wi-Fi 6": {"categoria": "Rede", "preco": 380.00},
    "DeepCool AK620": {"categoria": "Cooler", "preco": 400.00},
    "Cooler Master TD500 Mesh": {"categoria": "Gabinete", "preco": 650.00}
}

PEDIDOS = []
Lock = Lock() #Para garantir que as operações de escrita em PEDIDOS sejam thread-safe
Limitar_warnings_tempo_mili = 500  # Limite de tempo em milissegundos para warnings

metricas = { # Dicionário para armazenar as métricas de desempenho
    'trafego_total': 0,
    'tempo_total': 0,
    'tempo_medio': 0,
    'tempo_maximo': 0,
    'tempo_minimo': float('inf'),
    'tempo_inicio': perf_counter(),
    'tempo_fim': None,
    'erros_totais': 0,
    'erros_status': {},
    'latencia_maxima': 0,
    'latencia_minima': float('inf'),
    'latencia_total': 0,
    'latencia_media': 0,
    'num_requisicoes': 0,
    'requisicoes_por_endpoint': {},
    'requisicoes_por_metodo': {},
    'avisos_lentidao': 0,
    
}

def configurar_logger(): # Configura o logger para console e arquivo
    logger = getLogger("telemetria_api_logger")
    logger.setLevel(DEBUG)

    # Handler para console
    console_handler = StreamHandler()
    console_handler.setLevel(DEBUG)
    console_formatter = Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)

    # Handler para arquivo
    file_handler = FileHandler("16_04_26_telemetria.log")
    file_handler.setLevel(DEBUG)
    file_formatter = Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger

logger = configurar_logger()

try:
    import psutil
except ImportError:
    logger.warning("psutil não encontrado. Instale com 'pip install psutil' para métricas de CPU e memória.")
    psutil = None


def simula_latencia(tempo_minimo: int, tempo_maximo: int) -> int:
    t = randint(tempo_minimo, tempo_maximo) / 10
    sleep(t)
    return t

@API.get("/produtos")
def produtos():

    inicio = perf_counter() # Início da medição de tempo
    t = simula_latencia(0, 20)
    fim = perf_counter() # Fim da medição de tempo
    
    logger.info("Produtos listados")

    return PRODUTOS


@API.post("/produtos", status_code=status.HTTP_201_CREATED)
def pedido(nome_produto: str, response: Response):
    inicio = perf_counter() # Início da medição de tempo
    # Simulando latência
    t = simula_latencia(0, 15)

    try:
        if nome_produto not in PRODUTOS.keys():
            response.status_code = status.HTTP_400_BAD_REQUEST
            fim = perf_counter() # Fim da medição de tempo
            logger.warning(f"Pedido inválido: produto {nome_produto} não existe")
            return ({"status": "Produto não existe"})

        logger.info(f"Produto {nome_produto} selecionado")

        PEDIDOS.append(PRODUTOS[nome_produto])

        return {"status": "Pedido realizado com sucesso"}
    except Exception as e:
        response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return {"status": "Erro interno", "error": str(e)}


@API.get("/pedidos", status_code=status.HTTP_200_OK)
def listar_pedidos():
    inicio = perf_counter() # Início da medição de tempo
    # Simulando latência
    t = simula_latencia(0, 10)
    fim = perf_counter() # Fim da medição de tempo

    logger.info("Lista de pedidos retornada")
    return PEDIDOS

@API.get("/metricas")
def metricas():
    if psutil is None:
        logger.warning("Métricas não disponíveis: psutil não instalado")
        return {
            "error": "psutil não disponível. Instale com 'pip install psutil' para métricas de CPU e memória."
        }
    
    return {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent
    }