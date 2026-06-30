from functions.run_python_file import run_python_file


def main():
    print("1) main.py usage:")
    print(run_python_file("calculator", "main.py"))

    print("\n2) run calculator with args:")
    print(run_python_file("calculator", "main.py", ["3 + 5"]))

    print("\n3) run tests.py:")
    print(run_python_file("calculator", "tests.py"))

    print("\n4) outside directory:")
    print(run_python_file("calculator", "../main.py"))

    print("\n5) nonexistent file:")
    print(run_python_file("calculator", "nonexistent.py"))

    print("\n6) invalid file type:")
    print(run_python_file("calculator", "lorem.txt"))


if __name__ == "__main__":
    main()