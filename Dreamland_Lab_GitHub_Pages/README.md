# Dreamland Lab — HTML5 자동 갤러리

HTML 파일 또는 게임 폴더를 GitHub에 올리면 목록과 iframe 실행 페이지가 자동으로 만들어집니다. GitHub Pages 전용 정적 사이트이며 별도 서버, API 토큰 또는 데이터베이스가 필요하지 않습니다.

## 1. 최초 설치 (GitHub 웹사이트에서)

**기존 사이트와 충돌을 피하려면 새 저장소**(예: `dreamland-lab`)를 만드는 것을 추천합니다. 공개 저장소라면 GitHub Free에서 Pages를 이용할 수 있습니다.

1. ZIP을 압축 해제합니다. 저장소의 가장 바깥쪽에 아래 구조가 오도록 올립니다.
2. GitHub 저장소의 **Code → Add file → Upload files**에서 `apps`, `gallery`, `scripts` 폴더와 `README.md`를 드래그하여 업로드하고 Commit changes를 누릅니다.
3. 숨김 폴더 `.github`가 업로드되지 않을 수 있으므로 GitHub에서 **Add file → Create new file**을 선택합니다.
   - 파일 이름 입력칸에 정확히 `.github/workflows/deploy.yml`을 입력합니다. 슬래시를 쓰면 하위 폴더가 만들어집니다.
   - 압축을 풀어 나온 동일 경로의 `deploy.yml` 내용을 메모장으로 열어 전체 복사하고 GitHub 편집기에 붙여넣습니다.
   - 기본 브랜치(main 또는 master 등)에 Commit changes 합니다.
4. **Settings → Pages → Build and deployment → Source → GitHub Actions**를 선택합니다.
5. **Actions** 탭에서 **Publish HTML5 gallery to GitHub Pages** 워크플로를 엽니다.
   - **Run workflow** 버튼을 눌러 기본 브랜치에서 실행합니다.
   - 처음에 Pages 설정 전에 실행되어 실패했어도 설정 후 다시 실행하면 됩니다.
   - build와 deploy 작업이 모두 녹색으로 성공하면 Settings → Pages에서 **Visit site**를 누릅니다.
6. 사이트를 즐겨찾기하면 끝입니다. 이후에는 기본 브랜치에 작품을 올릴 때마다 자동 갱신됩니다.

예상 주소: `https://YOUR-ID.github.io/dreamland-lab/`. 저장소 이름과 계정 이름에 따라 달라지므로 GitHub에서 실제 주소를 확인하세요.

### GitHub Desktop 또는 Git을 사용하는 경우

새로 만든 저장소를 컴퓨터에 clone하고, 압축을 풀어 나온 폴더 **내부의 모든 파일**을 저장소 루트에 복사합니다. 숨김 폴더 `.github`도 포함해야 합니다. Commit & Push한 뒤 Settings → Pages → GitHub Actions를 선택하고 최초 워크플로를 실행합니다. 기존 저장소를 쓸 경우 파일 충돌과 기존 배포 워크플로를 먼저 확인하세요.

## 2. 이후 작품 추가 (HTML 파일 하나면 가능)

GitHub에서 `apps/` 폴더를 연 다음 Add file → Upload files로 HTML을 등록하고 커밋합니다. 예를 들어:

```
apps/
  dream_train.html
  magnetometer.html
  star-catcher/
    index.html
```

HTML 문서의 `<title>`이 자동으로 갤러리 제목이 됩니다. 제목이 없으면 파일명 또는 폴더명이 제목입니다. 별도의 등록 화면이나 인증 기능이 필요하지 않습니다.

한 파일만 올려도 전체 목록과 각각의 실행 페이지가 생성됩니다. 앱 삭제 또는 HTML 파일을 같은 경로로 교체하면 다음 배포에 반영됩니다.

### 선택 사항: 카테고리, 설명, 개발 상태, 썸네일

HTML의 head 안에 메타 정보를 써도 됩니다.

```html
<title>Dream Train</title>
<meta name="description" content="도시 사이를 여행하는 철도 게임">
<meta name="gallery:category" content="게임">
<meta name="gallery:status" content="버그 수정 필요">
```

HTML을 수정하지 않고 같은 이름의 JSON 파일을 추가해도 됩니다.

`apps/dream_train.json` 예시:

```json
{
  "title": "Dream Train",
  "category": "게임",
  "description": "도시 사이를 여행하는 철도 게임",
  "status": "버그 수정 필요"
}
```

JSON의 값이 메타 태그보다 우선합니다. 사용할 수 있는 카테고리는 **게임 / 유틸리티 / 기술 데모 / 기타**입니다. 모르는 카테고리는 기타로 들어갑니다. 상태는 자유롭게 작성할 수 있으며, 플레이 가능·완료·개발 중·버그 수정 필요·실험용은 색을 구분합니다.

`apps/dream_train.png`처럼 HTML과 이름이 같은 이미지 파일을 올리면 카드 썸네일이 됩니다. PNG, JPG, JPEG, WebP, GIF, AVIF를 인식합니다. 썸네일이 없으면 카테고리 기본 그림을 보여줍니다. 원하면 JSON에 `"thumbnail": "다른파일.webp"`를 설정할 수 있습니다(저장소 apps 내부의 이미지 파일).

### 여러 파일로 구성된 게임 / 앱

WebAssembly 게임이나 이미지·음원·JS 파일이 분리되어 있는 게임은 전용 폴더에 올립니다.

```
apps/
  my_game/
    index.html
    game.js
    music.ogg
    assets/
       sprite.png
    thumbnail.png
    app.json
```

폴더 내 `index.html`이 실행 파일입니다. 나머지 파일은 상대경로를 유지하기 때문에 기존 HTML 수정이 크게 필요하지 않습니다(절대경로 사용 앱은 프로젝트 사이트 경로에 맞게 수정해야 할 수 있음). 폴더형 작품의 다운로드 버튼은 모든 파일을 포함한 ZIP을 생성합니다. 단일 HTML의 다운로드는 그 HTML 파일 자체입니다. ZIP 파일만 업로드해도 자동 압축 해제되는 기능은 없습니다. 먼저 압축을 풀고 올리세요.

## 3. 로컬 테스트

Python 3.10 이상 설치 후 저장소 폴더에서 실행합니다.

```bash
python scripts/build.py
python -m http.server 8080 --directory _site
```

브라우저에서 `http://localhost:8080/`를 엽니다. Windows에 python 명령이 없다면 `py` 또는 `python3`를 써보세요. GitHub Actions에서는 기본 제공 Python으로 실행되므로 별도 설치할 필요가 없습니다.

## 4. 설정 / 동작

- 제목 변경: `gallery/config.json`
- 갤러리 화면: `gallery/style.css`, `gallery/gallery.js`
- 실행 페이지 기능: `gallery/play.js`
- HTML 추출 및 페이지 생성: `scripts/build.py`
- 배포 워크플로: `.github/workflows/deploy.yml`
- 생성 결과: `_site/` (Git에 올리지 않아도 됩니다)
- 목록은 Git의 마지막 수정 시간을 기준으로 최근 업데이트 작품이 먼저 옵니다. 초기 일괄 설치 시 같은 시각이면 제목순입니다.
- 공개 사이트에서 실행, 직접 새 탭 실행, 브라우저 전체화면, 다운로드를 지원합니다.
- iframe은 선택한 작품만 실행하여 갤러리 목록을 가볍게 유지합니다.
- 예제 `magnetometer.html`과 `star-catcher/`를 삭제해도 정상적으로 작동합니다.

## 5. 꼭 알아둘 점

- GitHub Pages에 올라간 파일은 인터넷에서 접근할 수 있으므로 비공개 프로젝트, 개인 자료, API 키를 등록하지 마세요. 이 갤러리는 직접 만든 신뢰할 수 있는 HTML 앱만 올리는 것을 전제로 합니다. iframe은 앱 호환성을 위해 같은 사이트의 스크립트를 허용하므로 악성 HTML의 보안 격리용이 아닙니다.
- 자기장 센서와 같은 기능은 크롬의 지원 여부, HTTPS, 브라우저 권한에 따라 동작이 달라집니다. iframe에선 일부 권한이 막힐 수 있으니 직접 실행 버튼을 사용하세요.
- HTML5에서 사용하는 JS, WebGL, WebAssembly는 브라우저 기능을 사용합니다. PHP, Python, Node 기반 게임 서버나 MMORPG 서버를 GitHub Pages 자체에서 실행할 수는 없습니다.
- 웹 업로드는 파일당 25 MiB 제한이 있습니다. 큰 파일은 GitHub Desktop/CLI를 사용하세요. Pages 전체 사이트의 최대 용량은 1 GB이며, 폴더형 작품의 ZIP 복사본도 포함되므로 용량이 큰 작품은 특히 주의하세요.
- Actions가 보이지 않을 때: 저장소의 Settings → Actions → General에서 Actions 정책을 확인합니다. 조직 정책이나 브랜치 보호 규칙으로 막힌 경우 권한이 필요할 수 있습니다.
- 배포가 실패했을 때: Actions → 실패한 실행 → build 또는 deploy 단계의 로그 확인. Pages Source가 GitHub Actions로 되어 있는지, 워크플로가 정확한 경로에 있는지 먼저 확인합니다.

공식 도움말:
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
