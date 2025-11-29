import sys
from backend.ca_app.routes import ingest_repo
from backend.ca_app.models import IngestGithubRequest


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/ingest_github.py <repo_url> [repo_name]")
        raise SystemExit(1)

    repo_url = sys.argv[1]
    repo_name = sys.argv[2] if len(sys.argv) > 2 else None

    req = IngestGithubRequest(repo_url=repo_url, repo_name=repo_name)
    resp = ingest_repo(req)
    print(resp)


if __name__ == "__main__":
    main()
