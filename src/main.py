import logging
import os

from src.Tokenizer import Tokenizer
from src.Handler import Handler, write_to_history, path_handler


def main() -> None:
    """
    Обязательнная составляющая программ, которые сдаются. Является точкой входа в приложение
    :return: Данная функция ничего не возвращает
    """
    initial_path = os.getcwd()
    while True:
        command_text = input(f"{os.getcwd()}$ ")
        try:
            logging.info(command_text)
            tokenizer = Tokenizer(command_text)
            tokenizer.tokenize()
            command = tokenizer.command
            tokens = tokenizer.tokens
            handler = Handler(command, tokens, initial_path, command_text)
            handler.start()

            logging.info("SUCCESS")
            write_to_history(command_text, initial_path)
            if command == 'cp' or command == 'rm' or command == 'mv':
                path = os.path.join(initial_path, ".commands")
                correct_command_text = [command]
                for token in tokens:
                    if token == '-r':
                        correct_command_text.append("-r")
                    else:
                        correct_command_text.append(os.path.abspath(path_handler(token)))
                with open(path, mode='a', encoding='utf-8') as f:
                    f.write(' '.join(correct_command_text))
        except InterruptedError:
            logging.info("CANCELLED")
        except PermissionError:
            logging.error("Permission Denied")
            print("Permission Denied")
        except UnicodeDecodeError:
            logging.error("Can't decode file")
            print("Can't decode file")
        except Exception as e:
            logging.error(e)
            print(e)


if __name__ == "__main__":
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    logging.basicConfig(level=logging.INFO,
                        filename="shell.log",
                        format="%(asctime)s - %(levelname)s %(message)s")
    file = logging.FileHandler(".commands", encoding="utf-8")
    main()
