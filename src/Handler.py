import os
import shutil
import re
from zipfile import ZipFile
import tarfile
from datetime import datetime

from src.constants import AVAILABLE_COMMANDS
from src.Tokenizer import Tokenizer

def path_handler(path):
    """
    Обработчик путей. Возвращает обработанный путь для os
    :param path: Путь
    :return: Обработанный путь
    """
    split_path = path.split("/")
    result_split_path = []
    for i in split_path:
        if i == '~':
            result_split_path.append(os.path.abspath(os.sep))
        else:
            result_split_path.append(i)
    correct_path = os.path.join(*result_split_path)
    return correct_path

def parent_path_check(path, initial_path):
    """
    Функция, проверяющая, является ли директория родительской для текущий
    :param path: Директория
    :param initial_path: текущая директория
    :return:
    """
    if path == os.path.abspath(os.sep):
        raise ValueError("You can't delete initial/parent/root path")
    elif path == initial_path:
        raise ValueError("You can't delete initial/parent/root path")
    elif initial_path == os.path.abspath(os.sep):
        return None
    return parent_path_check(path, os.path.dirname(initial_path))

def print_files(path):
    """
    Функция, печатающая вывод ls
    :param path: Путь
    :return: None
    """
    correct_path = path_handler(path)
    files = os.listdir(correct_path)
    for i in range(len(files)):
        if i % 6 == 5:
            print(file_handler(files[i]))
        else:
            if i == len(files) - 1:
                print(file_handler(files[i]), end='')
            else:
                print(file_handler(files[i]), end='\t')
    if len(files) % 6 != 0:
        print()


def file_handler(file):
    """
    Получает на вход название файла. Если в названии есть пробелы, то возвращается название в кавычках
    :param file: Название файла
    :return: Обработанное название файла
    """
    if ' ' in file:
        return f"'{file}'"
    return file

def get_mask(file):
    """
    Функция, возвращающая маску прав файла
    :param file: название файла
    :return: возвращает строку с правами
    """
    mask = str(oct(os.stat(file).st_mode))[-3:]
    result = ''
    if os.path.isdir(file):
        result += 'd'
    else:
        result += '-'
    for i in mask:
        if int(i) // 4 == 1:
            result += 'r'
        else:
            result += '-'
        if (int(i) // 2) % 2 == 1:
            result += 'w'
        else:
            result += '-'
        if int(i) % 2 == 1:
            result += 'x'
        else:
            result += '-'
    return result


def print_files_l(path):
    """
    Функция, печатающая вывод ls -l
    :param path: Путь
    :return: None
    """
    correct_path = path_handler(path)
    files = os.listdir(correct_path)
    print(f"total: {len(files)}")
    for file in files:
        path_to_file = os.path.join(correct_path, file)
        mask = get_mask(path_to_file)
        time = datetime.fromtimestamp(os.path.getmtime(path_to_file)).strftime('%Y-%m-%d %H:%M:%S')
        print(f"{mask} {time} {os.path.getsize(path_to_file)}\t{file_handler(file)}")

def path_exists(path):
    """
    Функция, проверяющая, существует ли данная директория. Если нет, то вызывает исключение
    :param path:
    :return: None
    """
    correct_path = path_handler(path)
    if not(os.path.exists(correct_path)):
        raise ValueError("Path does not exist")

def open_file(path):
    """
    Функция, возвращающая данные файла
    :param path: путь к файоу
    :return: данные файла
    """
    with open(path, 'r', encoding='utf-8') as file:
        return file.read()

def write_to_history(command, initial_path):
    """
    Функция, пишущая команду в .history по пути initial_path
    :param command: Команда
    :param initial_path: Путь
    :return: None
    """
    path = os.path.join(initial_path, '.history')
    f = open(path, encoding='utf-8')
    file_text = f.readlines()
    f.close()
    f = open(path, mode="a", encoding='utf-8')
    if len(file_text) == 0:
        f.write(f"1 {command}\n")
    else:
        i = str(int(file_text[-1].split()[0]) + 1)
        f.write(f"{i} {command}\n")
    f.close()

class Handler:
    """
    Класс, обрабатывающий команды
    :param command - команда
    :param tokens - аргументы команды
    :param initial_path - изначальный путь при инициализации
    :param command_text - текст команды, введенный пользователем
    """
    def __init__(self, command, tokens, initial_path, command_text):
        self.command = command
        self.tokens = tokens
        self.initial_path = initial_path
        self.command_text = command_text
        self.arguments = None
        self.optional_arguments = None

    def start(self):
        """
        Основной метод класса, вызывающий другие методы. В результате, инициализируется команда
        """
        self.tokens_analyzer()
        if self.command in AVAILABLE_COMMANDS:
            match self.command:
                case "ls":
                    self.ls()
                case "cd":
                    self.cd()
                case "cat":
                    self.cat()
                case "cp":
                    self.cp()
                case "mv":
                    self.mv()
                case "rm":
                    self.rm()
                case "zip":
                    self.zip()
                case "unzip":
                    self.unzip()
                case "tar":
                    self.tar()
                case "untar":
                    self.untar()
                case "grep":
                    self.grep()
                case "history":
                    self.history()
                case "undo":
                    self.undo()
        else:
            raise ValueError("Invalid command")

    def tokens_analyzer(self):
        """
        Анализатор токена. Выделяет обязательные и необязательные аргументы
        """
        arguments = []
        optional_arguments = []
        for token in self.tokens:
            if token.count('-') > 1:
                raise ValueError("Invalid argument")
            elif token.count('-') == 1:
                if token[0] != '-':
                    raise ValueError("Invalid argument")
                for char in token[1:]:
                    optional_arguments.append(f"-{char}")
            else:
                arguments.append(token)
        self.arguments = arguments
        self.optional_arguments = optional_arguments

    def ls(self):
        l_tag = False
        for optional_argument in self.optional_arguments:
            if optional_argument == "-l":
                l_tag = True
            else:
                raise ValueError("Invalid argument")
        if l_tag:
            if len(self.arguments) == 0:
                print_files_l(os.getcwd())
            elif len(self.arguments) == 1:
                for path in self.arguments:
                    path_exists(path)
                    print_files_l(path)
            else:
                for path in self.arguments:
                    path_exists(path)
                    print(f"{path}:")
                    print_files_l(path)
        else:
            if len(self.arguments) == 0:
                print_files(os.getcwd())
            elif len(self.arguments) == 1:
                for path in self.arguments:
                    path_exists(path)
                    print_files(path)
            else:
                for path in self.arguments:
                    path_exists(path)
                    print(f"{path}:")
                    print_files(path)


    def cd(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        if len(self.arguments) == 0:
            pass
        elif len(self.arguments) == 1:
            path = self.arguments[0]
            path_exists(path)
            if not(os.path.isdir(path_handler(path))):
                raise ValueError("This is not a directory")
            os.chdir(path_handler(path))
        else:
            raise ValueError("Too many arguments")

    def cat(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        for path in self.arguments:
            correct_path = path_handler(path)
            try:
                print(open_file(correct_path))
            except FileNotFoundError:
                raise FileNotFoundError("file not found")
            except PermissionError:
                raise PermissionError("Permission denied")
            except Exception:
                raise Exception("This file can't be opened")

    def cp(self):
        r_flag = False
        for optional_argument in self.optional_arguments:
            if optional_argument == "-r":
                r_flag = True
            else:
                raise ValueError("Invalid argument")
        if len(self.arguments) != 2:
            raise ValueError("Incorrect arguments count")
        if r_flag:
            path = path_handler(self.arguments[0])
            result_path = path_handler(self.arguments[1])
            path_exists(path)
            if os.path.isdir(path):
                try:
                    shutil.copytree(path, os.path.join(result_path, os.path.basename(path)))
                except Exception:
                    raise Exception("Can't copy this directory")
            else:
                try:
                    shutil.copy(path, result_path)
                except Exception:
                    raise Exception("Can't copy this file")
        else:
            path = path_handler(self.arguments[0])
            result_path = path_handler(self.arguments[1])
            path_exists(path)
            if os.path.isdir(path):
                raise Exception("Use -r to copy directory")
            try:
                shutil.copy(path, result_path)
            except Exception:
                raise Exception("Can't copy this file")



    def mv(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        if len(self.arguments) != 2:
            raise ValueError("Incorrect arguments count")
        path = path_handler(self.arguments[0])
        result_path = path_handler(self.arguments[1])
        path_exists(path)
        try:
            shutil.move(path, result_path)
        except Exception:
            raise Exception("Can't move this file/directory")

    def rm(self):
        r_flag = False
        for optional_argument in self.optional_arguments:
            if optional_argument == "-r":
                r_flag = True
            else:
                raise ValueError("Invalid argument")
        if len(self.arguments) > 1:
            raise ValueError("Too many arguments")
        if len(self.arguments) == 0:
            raise ValueError("You can't delete initial/parent/root path")
        path = path_handler(self.arguments[0])
        path_exists(path)
        if os.path.isdir(path) and r_flag:
            parent_path_check(os.path.abspath(path), self.initial_path)
            commit = input("Delete this directory? [Y/N] (N is default): ")
            if commit == "Y":
                try:
                    shutil.move(path, os.path.join(self.initial_path, ".trash"))
                except Exception:
                    raise Exception("Can't remove this directory")
            else:
                raise InterruptedError("command has been cancelled")
        elif os.path.isfile(path):
            try:
                shutil.move(path, os.path.join(self.initial_path, ".trash"))
            except Exception:
                raise Exception("Can't remove this file")
        else:
            raise Exception("You can't remove directory without -r flag")

    def zip(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        if len(self.arguments) != 2:
            raise ValueError("Incorrect arguments count")
        folder = path_handler(self.arguments[0])
        name = self.arguments[1]
        path_exists(folder)
        if os.path.isfile(folder):
            raise ValueError("This is not folder")
        try:
            with ZipFile(f"{name}.zip", "w") as zip_file:
                for dirpath, dirname, filenames in os.walk(folder):
                    if len(filenames) == 0:
                        zip_file.write(dirpath)
                    for file in filenames:
                        zip_file.write(os.path.join(dirpath, file))
            zip_file.close()
        except Exception:
            raise Exception("Error while creating zip file")

    def unzip(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        if len(self.arguments) != 1:
            raise ValueError("Incorrect arguments count")
        zipfile = self.arguments[0]
        try:
            with ZipFile(zipfile, "r") as zf:
                zf.extractall(os.getcwd())
            zf.close()
        except Exception:
            raise Exception("Can't extract this zip file")

    def tar(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        if len(self.arguments) != 2:
            raise ValueError("Incorrect arguments count")
        folder = path_handler(self.arguments[0])
        name = self.arguments[1]
        path_exists(folder)
        if os.path.isfile(folder):
            raise ValueError("This is not folder")
        try:
            with tarfile.open(f"{name}.tar.gz", "w:gz") as tar_file:
                for dirpath, dirname, filenames in os.walk(folder):
                    if len(filenames) == 0:
                        tar_file.add(dirpath)
                    for file in filenames:
                        tar_file.add(os.path.join(dirpath, file))
            tar_file.close()
        except Exception:
            raise Exception("Error while creating tar file")


    def untar(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        if len(self.arguments) != 1:
            raise ValueError("Incorrect arguments count")
        tar = self.arguments[0]
        try:
            with tarfile.open(f"{tar}", "r:gz") as tar_file:
                tar_file.extractall(os.getcwd())
            tar_file.close()
        except Exception:
            raise Exception("Can't extract this tar file")

    def grep(self):
        is_lower = False
        is_recursive = False
        for optional_argument in self.optional_arguments:
            if optional_argument == "-r":
                is_recursive = True
            if optional_argument == "-i":
                is_lower = True
        if len(self.arguments) > 2 or len(self.arguments) == 0:
            raise ValueError("Incorrect arguments count")
        if len(self.arguments) == 1:
            path = os.getcwd()
        else:
            path = path_handler(self.arguments[1])
        path_exists(path)
        try:
            if is_lower:
                reg = re.compile(self.arguments[0], flags=re.IGNORECASE)
            else:
                reg = re.compile(self.arguments[0])
        except Exception:
            raise ValueError("Incorrect regular expression")
        if is_recursive:
            if os.path.isfile(path):
                with open(path, "r", encoding='utf-8') as file:
                    lines = file.readlines()
                    for line in lines:
                        if reg.match(line) is not None:
                            print(line)
            else:
                for dirpath, dirnames, filenames in os.walk(path):
                    for file in filenames:
                        with open(os.path.join(dirpath, file), "r", encoding='utf-8') as file:
                            lines = file.readlines()
                            for line in lines:
                                if reg.match(line) is not None:
                                    print(line)
        else:
            if os.path.isfile(path):
                with open(path, "r", encoding='utf-8') as file:
                    lines = file.readlines()
                    for line in lines:
                        if reg.match(line) is not None:
                            print(line)
            else:
                raise ValueError("Can't use grep on directory without -r flag")



    def history(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Invalid argument")
        if len(self.arguments) == 0:
            f = open(os.path.join(self.initial_path, ".history"), encoding="utf-8")
            history_lines = f.readlines()
            f.close()
            for i in range(len(history_lines) - 1, -1, -1):
                print(history_lines[i].rstrip('\n'))
        else:
            if len(self.arguments) != 1:
                raise ValueError("Incorrect arguments count")
            count = int(self.arguments[0])
            f = open(os.path.join(self.initial_path, ".history"), encoding="utf-8")
            history_lines = f.readlines()
            if count > len(history_lines):
                raise IndexError("Too few commands in history")
            for i in range(len(history_lines) - 1, len(history_lines) - 1 - count, -1):
                print(history_lines[i].rstrip('\n'))

    def undo(self):
        if len(self.optional_arguments) > 0:
            raise ValueError("Incorrect argument count")
        if len(self.arguments) > 0:
            raise ValueError("Incorrect arguments count")
        path = os.path.join(self.initial_path, ".commands")
        f = open(path, mode="r", encoding="utf-8")
        history = f.readlines()
        if len(history) == 0:
            raise IndexError("There are no undoable commands in history")
        f.close()
        command_text = history.pop().rstrip('\n')
        f = open(path, mode="w", encoding="utf-8")
        f.write(''.join(history))
        f.close()
        tokenizer = Tokenizer(command_text)
        tokenizer.tokenize()
        command = tokenizer.command
        tokens = tokenizer.tokens
        if command == 'cp':
            cur = []
            for token in tokens:
                if token == '-r':
                    pass
                else:
                    cur.append(token)
            path_to_copy = cur[1]
            path_to_file = cur[0]
            path_to_del = os.path.join(path_to_copy, os.path.basename(path_to_file))
            handler = Handler('rm', ['-r', path_to_del], self.initial_path, command_text)
            handler.start()
        elif command == 'mv':
            path_when_moved, file_moved = os.path.split(tokens[0])
            path_to_move = tokens[1]
            handler = Handler('mv', [os.path.join(path_to_move, file_moved), path_when_moved], self.initial_path, command_text)
            handler.start()
        elif command == 'rm':
            path_to_del = ''
            for token in tokens:
                if token == '-r':
                    pass
                else:
                    path_to_del = token
            path_to_return, file = os.path.split(path_to_del)
            handler = Handler('mv', [os.path.join(self.initial_path, '.trash', file), path_to_return], self.initial_path, command_text)
            handler.start()
