from src.Handler import Handler, path_handler
from src.Tokenizer import Tokenizer
import os
import pytest

@pytest.mark.usefixtures("env_for_test")
@pytest.mark.parametrize(
    "values", [["ls", ".trash\tdir\tdir2\tdir3\ttemp_file1.txt\ttemp_file2.txt\ntemp_file3.txt\n"],
               ["ls dir", "file1.txt\tfile2.txt\tfile3.txt\n"],
               ["ls dir2", "'temp 1.txt'\n"],
               ["ls ddd", "Path does not exist\n"],
               ["rm -r", "You can't delete initial/parent/root path\n"],
               ["cp smsm 12", "Path does not exist\n"],
               ["mv smsm 12", "Path does not exist\n"],
               ["rm smsm", "Path does not exist\n"],
               ['cat smsm', "file not found\n"],
               ['cat temp_file1.txt', 'Hello World1\n'],
               ['cat temp_file2.txt', 'Hello World2\n'],
               ['untar 12123', "Can't extract this tar file\n"],
               ['unzip 12123', "Can't extract this zip file\n"],]
)
def test_handler_output(values, capfd):
   initial_path = os.getcwd()
   tokenizer = Tokenizer(values[0])
   tokenizer.tokenize()
   command = tokenizer.command
   tokens = tokenizer.tokens
   try:
       handler = Handler(command, tokens, initial_path, values[0])
       handler.start()
   except InterruptedError:
       pass
   except PermissionError:
       print("Permission Denied")
   except Exception as e:
       print(e)
   out, err = capfd.readouterr()
   assert out == values[1]

@pytest.mark.usefixtures("env_for_test")
@pytest.mark.parametrize(
    "values", ["cd dir"]
)
def test_cd(values, capfd):
    initial_path = os.getcwd()
    tokenizer = Tokenizer(values)
    tokenizer.tokenize()
    command = tokenizer.command
    tokens = tokenizer.tokens
    handler = Handler(command, tokens, initial_path, values)
    handler.start()
    assert os.getcwd() == os.path.join(initial_path, path_handler(tokens[0]))

@pytest.mark.usefixtures("env_for_test")
@pytest.mark.parametrize(
    "values", [["rm temp_file3.txt", ".trash\tdir\tdir2\tdir3\ttemp_file1.txt\ttemp_file2.txt\n"],
               ["rm temp_file2.txt", ".trash\tdir\tdir2\tdir3\ttemp_file1.txt\ttemp_file3.txt\n"]]
)
def test_rm(values, capfd):
    initial_path = os.getcwd()
    tokenizer = Tokenizer(values[0])
    tokenizer.tokenize()
    command = tokenizer.command
    tokens = tokenizer.tokens
    handler = Handler(command, tokens, initial_path, values[0])
    handler.start()
    handler = Handler('ls', [], initial_path, 'ls')
    handler.start()
    out, err = capfd.readouterr()
    assert out == values[1]
