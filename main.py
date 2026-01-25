from src.utils import load_config, setup_logger
from src.bank import Bank
from src.server import TCPServer

if __name__ == "__main__":
    config = load_config()

    setup_logger(config["log_file"])

    bank = Bank(config["data_file"])

    server = TCPServer(bank, config)
    server.start()