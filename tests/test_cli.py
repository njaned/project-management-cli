from main import run_cli
from utils.storage import StorageManager


def test_cli_full_workflow(tmp_path):
    db_file = str(tmp_path / "test_db.json")

    assert (
        run_cli(
            ["add-user", "--name", "Alex", "--email", "alex@dev.com"], db_path=db_file
        )
        == 0
    )
    assert run_cli(["add-user", "--name", "Alex"], db_path=db_file) == 1  # duplicate
    assert (
        run_cli(
            [
                "add-project",
                "--user",
                "Alex",
                "--title",
                "CLI Tool",
                "--due",
                "2027-01-04",
            ],
            db_path=db_file,
        )
        == 0
    )
    assert (
        run_cli(
            ["add-contributor", "--project", "CLI Tool", "--user", "Alex"],
            db_path=db_file,
        )
        == 0
    )
    assert (
        run_cli(
            [
                "add-task",
                "--project",
                "CLI Tool",
                "--title",
                "Build tests",
                "--assign",
                "Alex",
            ],
            db_path=db_file,
        )
        == 0
    )
    assert run_cli(["complete-task", "--id", "1"], db_path=db_file) == 0

    data = StorageManager(db_file).load()
    assert len(data["users"]) == 1
    assert len(data["projects"]) == 1
    assert data["tasks"][0]["status"] == "Completed"


def test_storage_handles_corrupted_json(tmp_path):
    db_file = tmp_path / "corrupt.json"
    db_file.write_text("{bad json", encoding="utf-8")
    data = StorageManager(str(db_file)).load()
    assert data == {"users": [], "projects": [], "tasks": []}
