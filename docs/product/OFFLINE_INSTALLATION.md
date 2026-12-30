# 安装与本地使用（0.2.8 候选）

OpenCoding 的运行时没有第三方依赖。离线使用时，先在一台具备构建条件的机器上生成本地 wheel，再把该 wheel 复制到目标机器安装。

## 安装统一 Agent 技能入口

如果只需要让 Agent 识别 OpenCoding，可以从 GitHub 仓库复制 `skills/opencoding/`；这不会把用户项目、密钥或 Provider 配置复制到 Agent 目录。

```powershell
git clone https://github.com/lixiyulai-hub/opencoding-apg.git
Set-Location .\opencoding-apg
Copy-Item .\skills\opencoding "$env:USERPROFILE\.workbuddy\skills\opencoding" -Recurse
```

将目标路径替换为对应宿主的用户技能目录即可。Codex、Claude、Cursor、WorkBuddy、CodeBuddy 和 Trae 使用同一个 `SKILL.md`；Claude 或 Cursor 需要显式 `/opencoding` 命令时，再复制 `skills/opencoding/commands/opencoding.md` 到宿主的 `commands` 目录。技能入口会优先使用仓库的 `python -m opencoding` 运行时；涉及审计、采用、变更计划和 Gate 的底层控制器仍使用 `adaptive-project-governance` 兼容实现。

复制技能不会安装 Python 运行时。若要从其他新项目调用同一份可信源码，可在已安装的 `opencoding/` 内建立仅供本机使用的 `runtime.local.json`，填写 `runtime_root`（OpenCoding 源码根目录）、`python`（解释器绝对路径）和可选 `apg_root`（已安装 APG 目录；没有另外安装就填仓库里的 `controllers/apg-0.3.0`）。该文件不要提交到 GitHub。Agent 应从运行时目录执行模块命令，并通过绝对 `--root` 指向你的新项目；两者不能混用。没有本机定位文件时，使用明确指定的源码目录或已安装的运行时，缺失时如实报告。

## 安装本地 wheel

在目标机器上创建或选择 Python 3.11 及以上版本的虚拟环境，然后仅从本地 wheel 安装：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --no-index --no-deps .\opencoding_local_entry-0.2.8-py3-none-any.whl
```

安装后可使用模块入口或命令入口。`--status` 是只读查询；尚未初始化时会返回 `not_initialized`，不会创建项目状态。

```powershell
python -m opencoding --root C:\path\to\local-project --status --json
opencoding --root C:\path\to\local-project --status --json
```

`--root` 必须是已经存在的项目目录。上面的虚拟环境激活命令适用于 Windows PowerShell；其他系统使用对应的虚拟环境 Python。不要把仓库测试通过等同于所有平台已验收。

## 安装来源诊断与阶段报告

0.2.8 候选新增离线 preflight。源码目录中可运行以下独立脚本；它不导入发现的运行时、不安装依赖、不改项目、不调用模型：

```powershell
python -B scripts/opencoding_preflight.py --runtime-root . --skill skills/opencoding/SKILL.md
```

需要同时检查 APG 时，追加 `--apg-root <实际的adaptive-project-governance目录>`。安装包中可用 `python -m opencoding.preflight`；若怀疑同名包遮蔽，使用可信源码目录中的独立脚本。报告包含实际解释器、import origin、文件摘要、skill 内容差异及 `native-only`、`native+apg`、`apg-only`、`unavailable` 路由。APG 文件存在不代表组合兼容验收通过；诊断不完整或不匹配时退出 2。manifest 的 `source_base_commit` 是构建基线，未提交候选由文件摘要识别。修改运行时代码或入口后须先运行 `python -B scripts/build_installation_manifest.py`，再构建分发包。

按会话查看阶段证据：

```powershell
python -m opencoding --root C:\path\to\authorized-project --stage-report SESSION_ID
```

此报告只读，分别列出计划采用、当前文档预览、项目执行记录、Gate 回执和文档事务。项目级回执可能属于其他会话；报告不把它们累计为当前会话验收，不从执行成功推断真实 Host 或独立审核，也不把用户开发授权当作用户验收。

## 确认独立业务场景

已有会话可以接收用户确认的场景 JSON 数组，每项必填 `id`、`title`、`actor`、`action`、`result`、`source`，可选 `input`、`failure` 和非空字符串数组 `acceptance`。例如：

```json
[{"id":"knowledge-search","title":"知识搜索","actor":"访客","action":"搜索验证码问题","result":"显示关联指南","source":"confirmed-project-requirements","input":"收不到验证码","failure":"无结果时显示明确提示","acceptance":["相关指南可打开","空结果有提示"]}]
```

用户确认这些场景后运行：

```powershell
python -m opencoding --root C:\path\to\authorized-project --confirm-scenarios SESSION_ID C:\path\to\scenarios.json
```

此命令写入会话事实簿；每个场景进入实现和验证任务，并绑定当时的需求摘要。场景变更会使旧计划绑定失效，需求变更后需重新确认场景。它提供显式确认入口，尚不代表任意自然语言需求已经能自动拆成完整业务旅程。

## 可选的本地工作台

安装包也包含浏览器工作台，可从命令行启动：

```powershell
python -m opencoding.workbench --workspace C:\path\to\OpenCoding-projects --port 0
```

工作台会创建指定工作区，绑定 `127.0.0.1` 的可用端口，并打开浏览器。若只想手动打开，追加 `--no-browser`，再访问终端输出的完整地址。地址包含本次运行的访问令牌，不要分享。使用 Ctrl+C 停止服务；项目数据保留。它是本机入口，不应作为公网服务部署。

未配置 AI 时，可以创建/打开项目、填写需求、查看本地规划及按精确预览生成文档。AI 评估和代码生成需要另外配置并授权提供方调用；保存配置不等于接入核实，工作台的连接测试也不会把网关首页或 HTTP 404 当成凭据有效。只有真实评估返回绑定完整的结构化结果，才可进入评估确认；生成结果也不等于验收通过。工作台配置保存在用户级目录（Windows 下为 `%LOCALAPPDATA%/OpenCoding/ai_provider.json`），可能含密钥，不应提交到仓库或包含在分发包里。

本地 CLI/API 不依赖工作台运行。CLI 的 `--autorun lendreg --mock-ai` 是明确标记的合成示例，不证明真实 AI 接通或生成了可交付产品。真实自主模式读取 `OPENCODING_AI_BASE_URL`、`OPENCODING_AI_API_KEY` 和 `OPENCODING_AI_MODEL`；只能在提供方、费用及执行范围已有授权时启用。

OpenAI 兼容适配器使用 Chat Completions 协议，并在 `OPENCODING_AI_BASE_URL` 后追加 `/chat/completions`；基础地址应包含提供方要求的路径前缀（例如 `/v1`）。这不等于支持 Responses 协议。浏览器首页可打开或模型目录可读取，都不代表结构化评估已成功。

`OPENCODING_AI_MAX_TOKENS` 在导入适配器时读取，须在启动项目进程前设置。OpenAI 兼容请求通过 `max_tokens` 发送该输出上限，WorkBuddy 网关沿用其对应字段；默认值为 `32768`，`0` 表示省略上限字段、使用服务端默认值。它不是人民币总费用限制，输入、服务端附加上下文及超时请求的计费仍取决于提供方。有限额度测试应先设置小上限并核对账单；失败或超时后不要盲目重试或提高上限。项目测试使用独立进程环境变量即可，无需更改 Codex 配置。

## 已安装包中的 agent 使用

已安装的 wheel 提供 `python -m opencoding`、`opencoding` 和 Python 模块 API，以及上述可选工作台。以下会话、预览、文档事务和 scheduler 用法使用已有本地项目的绝对 `--root` 或 `root`，不需要 Provider 或外部服务；包内另外提供的 AI 接口可能访问网络，不能把整个包称为“无网络能力”。这里不承诺 MCP server 或特定 Host 集成。

先用帮助和只读状态确认入口及本地状态：

```powershell
python -m opencoding --help
python -m opencoding --root C:\path\to\authorized-project --status --json
```

`--status --json` 的成功状态为 `not_initialized`、`not_found` 或 `ready`；状态查询错误以 `{"error":{"code":"..."}}` 输出到标准错误。不要把这个稳定的 status JSON 约定扩展为交互式向导或所有 CLI 错误的通用协议。没有 `--create`、`--apply`、`--requeue` 或其他未在 `--help` 中出现的开关。

交互式 CLI 会在开始时创建或恢复会话；创建/回答会写本地会话，只有在操作者确认精确 preview 范围后才会尝试生成本地文档。`--preview` 和 `--status` 是查看入口；`--rollback TRANSACTION_ID` 是本地回滚操作。

已安装包中可直接调用的会话/文档 API 是：`create_session(root, goal)`、`session_view(root, session_id, *, include_preview=False)`、`list_sessions(root)`、`submit_answer(root, session_id, expected_revision, question_id, answer)`、`preview_session(root, session_id)`、`approve_preview(preview, *, expires_in_seconds=300)`、`apply_approved(root, approval)` 和 `rollback(root, transaction_id)`。创建会话和提交回答会在文档 apply 前写入本地会话；`preview_session` 是查看精确 targets 和 diff 的零写入步骤；`approve_preview` 只校验完整 preview 并在内存中生成到期的本地 approval；只有调用方已记录用户对该 exact reviewed root、targets 和 diff 的授权后，才应调用 `apply_approved`。不能自行构造 approval，也不能把其中的 `approved` 字段当成外部授权。对 `busy` 或 `stale` 结果，停止当前流程、重新读取并重新 preview，不得继续 apply。

已安装包也导出 `opencoding.scheduler.read_snapshot(root, task_id=None)`、`recover(root)` 和 `requeue(root, task_id, idempotency_key)`。只有 `read_snapshot` 以及 CLI 的 `--status` 是零写入状态查看；它们不会初始化、迁移或恢复 scheduler。`recover` 和 `requeue` 都会构造 `Scheduler`，而构造 scheduler 会初始化/迁移本地状态并执行恢复；它们是需要授权本地范围的写入操作。`get_task` 与 `list_runs` 也构造 scheduler，因此不能仅因最后查询而标记为零写入。`requeue` 需要匹配 idempotency key，可能因状态或 attempt 限制被拒绝；`recover` 仅恢复遗留运行记录，二者都不会单独执行任务，也不会把 TaskPlan 变成真实执行。

应先检查每次返回的 `status`，并把 `ServiceError.code`、`ValueError` 或 `SchedulerSnapshotError` 作为调用方处理的本地失败，而不是解析人类可读错误文本。不要把 `--status --json` 的稳定状态错误格式扩展为交互式向导或所有 CLI 模式的统一 JSON 协议。源码仓库中的更完整说明位于 `docs/product/AGENT_NATIVE_USE.md`，但该源文件不包含在当前 wheel；本节已列出安装后所需的调用顺序和限制。

## 在开发机生成分发包

源代码构建使用已安装的 `setuptools>=83`。在离线环境中，构建机必须预先具备满足该版本要求的构建后端；构建过程不会下载依赖。本文档也是分发包的专用说明文件，不会因此把其他 `docs` 目录或根目录 README 一并加入分发包。

可以通过 Python 的构建后端接口在本地输出目录中先生成 source distribution（sdist）和 wheel：

```powershell
python -c "import pathlib, setuptools.build_meta as backend; out=pathlib.Path('dist'); out.mkdir(exist_ok=True); print(backend.build_sdist(str(out))); print(backend.build_wheel(str(out)))"
```

发布前可在独立目录中解开本地 sdist，再使用同一台构建机的本地后端从该源归档重建 wheel；目标机器只安装这个本地重建的 wheel。构建机不应依赖网络下载构建后端。

开发时也可以直接从源代码运行：

```powershell
python -m opencoding --root C:\path\to\local-project --status --json
```

生成文档仍需在本地交互流程中确认精确写入范围，生成的本地事务可通过 `--rollback` 回滚。安装与上述本地文档流程不需要调用 AI；启用可选提供方能力时，应分别核验授权、调用结果和交付结果。分发包验证不代表真实 Host、生产部署或下游产品已经验收。
