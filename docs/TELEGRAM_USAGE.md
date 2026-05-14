# Telegram / Hermes Gateway 사용법

이 프로젝트는 별도 텔레그램 봇이 아니라, 현재 Hermes Telegram gateway에서 **도구 실행 요청**으로 호출하는 방식이 1차 사용법입니다.

## 바로 쓰는 문장

Telegram에서 Hermes에게 이렇게 말하면 됩니다.

```text
Agent Org Runtime에서 research-worker 목록 보여줘.
```

```text
Agent Org Runtime으로 research-worker 작업 결과 3개 기록하고 승격 평가해줘.
```

```text
Agent Org Runtime으로 실패 사례를 lesson package로 만들어줘. 실패: 1차 자료 확인 없이 요약함. 교정: 1차 자료를 먼저 확인하고 출처를 붙인다.
```

Hermes는 내부적으로 아래 wrapper를 실행하면 됩니다.

```bash
/Users/taikhan/Documents/hermes-vault/tasks/agent-org-runtime/bin/agent-org list-agents
/Users/taikhan/Documents/hermes-vault/tasks/agent-org-runtime/bin/agent-org evaluate-promotion --agent-id research-worker
```

## 직접 터미널에서 쓰기

```bash
cd /Users/taikhan/Documents/hermes-vault/tasks/agent-org-runtime
source .venv/bin/activate
python -m agent_org_runtime.cli list-agents
python -m pytest -q
```

또는 wrapper 사용:

```bash
/Users/taikhan/Documents/hermes-vault/tasks/agent-org-runtime/bin/agent-org list-agents
```

## Telegram에서 되는 것 / 안 되는 것

### 지금 바로 가능

- Hermes에게 자연어로 요청
- Hermes가 로컬 CLI 실행
- 결과를 Telegram으로 요약 전달
- 필요하면 파일/로그/레슨 패키지 생성

### 아직 안 만든 것

- `/agent-org` 같은 Telegram 전용 slash command
- 독립 텔레그램 봇
- Hermes 내부 정식 toolset 등록
- LLM 에이전트 자동 실행/하위 에이전트 생성

## 권장 다음 단계

1. Hermes Skill로 등록해서 매번 명령어를 기억하지 않게 만들기
2. Hermes Toolset으로 등록해서 `agent_org_runtime`을 정식 도구처럼 호출하게 만들기
3. Telegram slash command까지 원하면 Hermes gateway 코드에 command handler 추가하기

현 단계에서는 1번 Skill 등록이 가장 효율적입니다.
