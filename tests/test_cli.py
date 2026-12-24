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


def test_cli_error_cases(tmp_path):
    db_file = str(tmp_path / "test_db.json")

    assert (
        run_cli(
            ["add-project", "--user", "Ghost", "--title", "Orphan"], db_path=db_file
        )
        == 1
    )
    assert (
        run_cli(
            ["add-task", "--project", "Missing", "--title", "Nope"], db_path=db_file
        )
        == 1
    )
    assert run_cli(["complete-task", "--id", "999"], db_path=db_file) == 1


def test_cli_filtering_and_invalid_date(tmp_path):
    db_file = str(tmp_path / "test_db.json")

    assert run_cli(["add-user", "--name", "Sam"], db_path=db_file) == 0
    assert (
        run_cli(
            ["add-project", "--user", "Sam", "--title", "Bad Date", "--due", "invalid"],
            db_path=db_file,
        )
        == 1
    )
    assert (
        run_cli(
            [
                "add-project",
                "--user",
                "Sam",
                "--title",
                "API App",
                "--due",
                "2027-02-01",
            ],
            db_path=db_file,
        )
        == 0
    )
    assert run_cli(["list-projects", "--user", "Sam"], db_path=db_file) == 0
    assert run_cli(["list-tasks", "--project", "API App"], db_path=db_file) == 0
    assert run_cli(["list-users"], db_path=db_file) == 0


def test_logger_writes_to_file(tmp_path):
    from utils.logger import get_logger

    log_path = tmp_path / "test.log"
    test_logger = get_logger(name="test_logger_unique", log_file=str(log_path))
    test_logger.info("Smoke test log entry")
    assert log_path.exists()
    assert "Smoke test log entry" in log_path.read_text(encoding="utf-8")
