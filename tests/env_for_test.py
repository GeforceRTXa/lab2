import pytest
import os

@pytest.fixture(scope="function")
def env_for_test(tmp_path):

    main_cwd = os.getcwd()
    os.chdir(tmp_path)
    temp_main_dir = str(tmp_path)

    with open("temp_file1.txt", "w") as f:
        f.write("Hello World1")
        f.close()
    with open("temp_file2.txt", "w") as f:
        f.write("Hello World2")
        f.close()
    with open("temp_file3.txt", "w") as f:
        f.write("Hello World3")
        f.close()

    os.mkdir("dir")
    os.mkdir(".trash")

    with open("dir/file1.txt", "w") as f:
        f.close()
    with open("dir/file2.txt", "w") as f:
        f.close()
    with open("dir/file3.txt", "w") as f:
        f.close()

    os.mkdir(os.path.join(temp_main_dir, "dir2"))
    with open("dir2/temp 1.txt", "w") as f:
        f.close()
    os.mkdir(os.path.join(temp_main_dir, "dir3"))

    yield tmp_path
    os.chdir(main_cwd)
