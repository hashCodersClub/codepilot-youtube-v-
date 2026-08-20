from tools import (
    list_files,
    search_files,
    read_file,
    write_file,
)


def test_list_files():

    result = list_files()

    assert isinstance(result, list)
    assert "app/main.py" in result


def test_read_file():

    result = read_file(
        "app/main.py"
    )

    assert "FastAPI" in result


def test_search_files():

    result = search_files(
        "FastAPI"
    )

    assert isinstance(result, list)
    assert any(
        "app/main.py" in item
        for item in result
    )


def test_write_and_read_file():

    path = "test_agent_file.txt"

    content = "CodePilot test"

    write_result = write_file(
        path,
        content,
    )

    assert "Successfully wrote" in write_result

    read_result = read_file(path)

    assert read_result == content