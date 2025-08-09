# AutoAssure

一套轻量化的自动化测试平台，支持接口、Web、App 自动化；支持混用、环境切换、数据库操作、文件上传及 Mock 系统。

## 功能清单
- 接口测试：基于 `httpx`
- Web 测试：基于 `Playwright`（可选）
- App 测试：基于 `Appium`（可选）
- 混合编排：用例支持 API/Web/App/DB/Wait/FileUpload 混用
- 环境切换：YAML 管理多环境（BaseURL、Headers、DB DSN、浏览器、Appium 配置）
- 数据库操作：任意 DSN 直连执行 SQL
- 文件上传：`POST /api/files/upload`
- Mock 系统：`/api/mocks` CRUD + `/mock/*` 动态转发

## 目录结构
```
server/
  app/
    core/          # 配置与平台数据库（SQLite）
    routers/       # REST API 路由
    services/      # 执行器与领域服务
    models/        # SQLAlchemy 模型（Mock 规则）
    schemas/       # Pydantic 模型
    templates/     # 极简 UI
    static/        # 静态资源
  configs/
    envs.yaml      # 环境配置（首次可复制 example）
    samples/       # 示例 Flow
  tests/           # pytest 用例
```

## 快速开始（本机）
1. 进入目录并安装依赖
   ```bash
   cd server
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. 初始化环境配置
   ```bash
   mkdir -p configs && cp configs/envs.example.yaml configs/envs.yaml
   ```
3. 启动服务
   ```bash
   uvicorn app.main:app --reload --port 8000
   # 打开 http://localhost:8000 以及 http://localhost:8000/docs
   ```

> 若需要 Web 测试，请安装浏览器：`playwright install`。

## Docker 运行
```bash
cd server
docker build -t autoassure:latest .
docker run -it --rm -p 8000:8000 -v $(pwd):/app autoassure:latest
```

## API 速览
- 环境：
  - `GET /api/environments/` 列表
  - `PUT /api/environments/{name}` 新增/更新
  - `DELETE /api/environments/{name}` 删除
- 文件上传：
  - `POST /api/files/upload`
- Mock：
  - `GET /api/mocks/` 列表
  - `POST /api/mocks/` 新建
  - `PATCH /api/mocks/{id}` 更新
  - `DELETE /api/mocks/{id}` 删除
- Runner：
  - `POST /api/runner/run` 执行混合用例（传 JSON/YAML 结构）

### Flow 示例（YAML/JSON 皆可）
```yaml
env: dev
steps:
  - type: api
    method: GET
    path: /mock/hello
  - type: web
    actions:
      - action: goto
        url: https://example.com
      - action: assert_text
        selector: h1
        text: Example Domain
  - type: db
    sql: "SELECT 1 as one"
  - type: wait
    seconds: 1
```

### Web 执行器说明
- 首次执行需安装浏览器：`playwright install`
- `envs.yaml` 可配置：
  ```yaml
  dev:
    web_browser: chromium  # 支持 chromium, firefox, webkit
    web_headless: true
  ```

### App 执行器说明
- 确保 Appium Server 已启动，`envs.yaml` 示例：
  ```yaml
  dev:
    appium_server: http://localhost:4723/wd/hub
    app_caps:
      platformName: Android
      automationName: UiAutomator2
      deviceName: emulator-5554
      appPackage: com.example
      appActivity: .MainActivity
  ```

### 数据库操作
- 在 `envs.yaml` 中配置 `db_dsn`，例如：
  - SQLite: `sqlite+pysqlite:///./dev.db`
  - Postgres: `postgresql+psycopg://user:pass@host:5432/db`
  - MySQL: `mysql+pymysql://user:pass@host:3306/db`

## 测试
```bash
cd server
pytest -q
```

## 许可证
遵循仓库根目录的 LICENSE。