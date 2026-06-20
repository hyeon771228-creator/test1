# 반도체_위험물_TMS_system

이 저장소는 간단한 Python 기반 서버(플라스크 등)를 포함합니다. 다른 사용자가 쉽게 실행할 수 있도록 Docker 이미지와 GitHub Actions 워크플로우를 추가했습니다.

빠른 시작

- Clone the repo:

```
git clone <your-repo-url>
cd <repo-folder>
```

- 로컬 Docker로 실행 (권장):

```
docker compose up --build
```

서비스는 기본적으로 `http://localhost:5000` 으로 노출됩니다.

- Python으로 직접 실행 (로컬 개발):

```
cd server
python -m venv .venv
./.venv/Scripts/Activate.ps1   # Windows PowerShell
pip install -r requirements.txt
python app.py
```

CI / 배포

- GitHub에서 태그를 생성하면 워크플로우가 Docker 이미지를 GitHub Container Registry(GHCR)로 빌드/퍼시시합니다.
- 태그 예: `git tag v1.0.0 && git push origin v1.0.0`

추가 도움 필요하면 알려주세요.
