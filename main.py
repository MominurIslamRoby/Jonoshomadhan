from storage import JSONStorage
from issue_manager import IssueManager
from interface import launch_app


def main():
    """Start the Jonoshomadhan application."""

    storage = JSONStorage("data/issues.json")
    issue_manager = IssueManager(storage)

    launch_app(issue_manager)


if __name__ == "__main__":
    main()
