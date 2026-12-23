# Zimaflow

<p align="center">
  <a href="https://github.com/zima-explorer/zima-flow/releases"><img src="https://img.shields.io/github/v/release/zima-explorer/zima-flow?style=flat-square" alt="最新版本"></a>
  <a href="https://github.com/zima-explorer/zima-flow/stargazers"><img src="https://img.shields.io/github/stars/zima-explorer/zima-flow?style=flat-square&logo=github" alt="Stars"></a>
  <a href="https://github.com/zima-explorer/zima-flow/network/members"><img src="https://img.shields.io/github/forks/zima-explorer/zima-flow?style=flat-square" alt="Forks"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/zima-explorer/zima-flow?style=flat-square" alt="MIT 许可"></a>
</p>

[English](README.md) | [简体中文](README.zh-CN.md)

## 为什么使用 Zimaflow

AI Coding 让实现变快，但需求边界、关键决策、验证结果和上下文也更容易散落在对话、分支与人的记忆里。Zimaflow 是把这些环节重新接稳的工作流层：让一次需求能够执行、复核，也能在中断后继续。

它为个人开发者和小团队带来三项直接收益：

- **减少不必要的返工**：在开始实现前，先对齐目标、范围和验收标准。
- **可复核的证据**：把任务与规范连接到实现检查，而不是把一段对话当成“已完成”的证明。
- **跨 session 续接**：在 handover 中保留当前状态、未决问题和下一步，不必让新的 session 从头猜测。

Zimaflow 不是 AI 编程 agent，不是项目管理系统，也不是个人工作区的镜像。它与 Claude Code、Codex 和 WorkBuddy 配合，为已有的编码能力补上一条可靠的工程流程。

## 1.22.18 有什么更新

本版本将项目内轻量经验沉淀判断标准（`references/experience-capture.md`）纳入公开
运行时白名单，提供三镜头判断、九类垃圾自检、事实核验、去重否决及同类坑 3 次升级
回写 `AGENTS.md` / 项目规则的完整规范。同时包含 `proto-review` 结构化状态索引与
静态预检脚本（`scripts/proto-review-check.py`）、工作流 PNG 图，以及 `proto-review`
与 `route-decision-recorder` 的中文优先描述。

### 此前版本

Zimaflow 1.22.15 把「OpenSpec 工作区缺失」与「项目未初始化」区分开。当项目清单
已存在但 `openspec/config.yaml` 缺失时，Doctor 报告 `openspec_config_missing` 并
指向 `openspec init`，而不是重复执行在该状态下无效的 `project init`。

Zimaflow 1.22.14 为共用 CLI 工作流增加了简短的项目入口。`host-profile --emit-entry`
输出适合对应宿主的 Markdown 指令块，用于开始任务、续接交接和收尾。指令块给出
规则文件位置以及在新会话确认加载的方法。

Zimaflow 1.22.13 新增一等 Trae 项目包与安全的旧状态迁移：

- Trae 项目包将常驻规则与按需 Skills 分开，保留项目已有的 AGENTS.md，并输出可供复核的机器可读 host profile。
- Doctor 会检查生成的 Trae 包、host profile、runtime 入口和规则/Skill 边界，通过后才报告 ready。
- 旧 Specflow 状态可先审计再迁移；迁移时保留原文件、生成 SHA-256 回执，遇到歧义或冲突则 fail closed，不静默改写。
- 公开包继续保留完整跨宿主能力，包括 state、recall、drift-check、release-check 与 session close。

此前版本的 Reviewer–Executor 复盘、Golden-case Eval、原型评审与人工最终验收，以及高风险改动的人类接手者检查继续保留。

## 工作流如何运转

路由需求 → 确认轻量契约 → 拆解 first slice → 有纪律地实现 → 验证结果 → 交接、收口并沉淀可复用经验。

Zimaflow 会先按改动规模选择合适的流程档位：

- **Quick：**低风险、聚焦的小改动；确认目标、范围和完成证据即可，不额外制造流程产物。
- **Standard：**范围可控的功能或扩展；先对齐短 brief，拆解工作，并验证关键路径。
- **Full：**跨模块或高风险改动；通过已确认的契约和 OpenSpec，让决策、交付和审核均可追溯。

复杂改动时，Zimaflow 协调 OpenSpec 承接规范与实现工作流；小改动时，则在不引入重流程的前提下守住范围和证据。

![Zimaflow 工作流](assets/zimaflow-workflow.png)

## 保持轻量

多数需求从 brief 开始，而不是完整 spec。只有改动足够复杂或风险足够高时，Zimaflow 才提升流程等级。它把重要判断变得可见、可供人复核，但不会把每个任务都变成合规仪式。

## 快速开始

先安装你所使用宿主的 CLI。本仓库包含 Zimaflow 1.22.18。

Claude Code：

```sh
claude plugin marketplace add zima-explorer/zima-flow
claude plugin install zimaflow@zimaflow
```

Codex：

```sh
codex plugin marketplace add zima-explorer/zima-flow
codex plugin add zimaflow@zimaflow
```

### 加入项目入口

在公开发行仓的 checkout 中为所用宿主生成入口：

```sh
./runtime/zimaflow/bin/zimaflow host-profile codex --emit-entry
```

宿主名可用 `codex`、`claude-code`、`workbuddy` 或 `trae`。命令将指令块打印到
标准输出。将它合入输出指定的项目规则文件，并保留项目原有指令。Trae 需要配合已生成的
Trae 项目适配器使用。开启新会话，按指令块中的验证步骤确认宿主已加载入口。

## 受限网络

上面的 owner/repository 命令通过 GitHub HTTPS 获取仓库。若 HTTPS 受限，可通过 SSH clone 后，从父目录注册本地 checkout：

```sh
git clone git@github.com:zima-explorer/zima-flow.git
claude plugin marketplace add ./zima-flow
codex plugin marketplace add ./zima-flow
```

## 验证安装

```sh
claude plugin list
codex plugin list
```

WorkBuddy 使用已初始化的 Zimaflow 项目。项目至少应包含 `.zimaflow/project.yaml` 与 `openspec/config.yaml`：

```sh
ZIMAFLOW_ROOT=/absolute/path/to/zima-flow
PROJECT_ROOT=/absolute/path/to/your-project

"$ZIMAFLOW_ROOT/runtime/zimaflow/bin/zimaflow" --version
"$ZIMAFLOW_ROOT/runtime/zimaflow/bin/zimaflow" doctor workbuddy \
  --project "$PROJECT_ROOT" \
  --runtime-manifest "$ZIMAFLOW_ROOT/adapters/workbuddy/runtime-manifest.yaml"
```

## WorkBuddy

WorkBuddy 通过 `adapters/workbuddy/runtime-manifest.yaml` 使用 `runtime/zimaflow` 中的可移植运行时，不需要单独的 marketplace 入口。

## 更新或移除

```sh
claude plugin update zimaflow@zimaflow
claude plugin uninstall zimaflow@zimaflow
claude plugin marketplace remove zimaflow

codex plugin marketplace upgrade zimaflow
codex plugin remove zimaflow@zimaflow
codex plugin add zimaflow@zimaflow

# 或者彻底移除安装和 marketplace。
codex plugin remove zimaflow@zimaflow
codex plugin marketplace remove zimaflow
```

## 验证发行内容

release manifest 用于验证不可变发行 payload。请 checkout 要验证的 tag，避免使用包含后续本地改动的 working copy。本版本执行：

```sh
git clone https://github.com/zima-explorer/zima-flow.git
cd zima-flow
git checkout v1.22.18
./verify-release.sh --distribution .
```

verifier 会检查版本、manifest 结构、artifact hash 与已记录 payload 是否发生漂移。

## 包含内容

- Claude Code plugin：`plugins/claude`
- Codex plugin：`plugins/codex`
- WorkBuddy adapter：`adapters/workbuddy`
- 共享 runtime：`runtime/zimaflow`

## 完整性与信任边界

`release-manifest.yaml` 记录了 artifact 与 payload 的预期 hash。verifier 会重新计算它们，用于发现 checkout 与已记录发行内容之间的漂移。

manifest 没有签名，因此这项检查不能证明发布者身份，也不构成密码学真实性证明。

## 许可证

Zimaflow 使用 MIT License。参见 [LICENSE](LICENSE) 与 [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)。
