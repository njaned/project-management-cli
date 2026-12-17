import pytest

from models.project import Project
from models.task import Task
from models.user import User


def test_user_validation_and_serialization():
    user = User(name="  Alex  ", email="alex@dev.com", id=1)
    assert user.name == "Alex"
    reconstructed = User.from_dict(user.to_dict())
    assert reconstructed.id == 1
    assert reconstructed.name == "Alex"
    assert reconstructed.email == "alex@dev.com"


def test_user_rejects_empty_name():
    with pytest.raises(ValueError):
        User(name="   ")


def test_project_due_date_and_contributors():
    project = Project(title="CLI Tool", user_id=1, due_date="Jan 4, 2027", id=1)
    assert project.due_date == "2027-01-04"
    project.add_contributor(2)
    project.add_contributor(2)  # duplicate ignored
    assert project.contributor_ids == [2]


def test_project_rejects_invalid_due_date():
    with pytest.raises(ValueError):
        Project(title="CLI Tool", user_id=1, due_date="not-a-date")


def test_task_lifecycle_and_validation():
    task = Task(title="Write tests", project_id=1, id=1)
    assert task.status == "Pending"
    task.mark_complete()
    assert task.status == "Completed"
    with pytest.raises(ValueError):
        task.status = "InvalidStatus"
