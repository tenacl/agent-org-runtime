# Agent Org Runtime 별도 하네스 구현 계획

## 목표

`research-worker`가 개념 카드가 아니라, 타이칸과 직접 대화하거나 task를 받아 실제로 수행하고, 검증받고, 경험 로그에 남는 구조를 만든다.

## 왜 별도 하네스가 필요한가

현재 MVP는 Agent Card, Experience Store, Promotion Policy, Lesson Store, Training Loop를 제공한다. 하지만 대화형 에이전트가 되려면 다음이 추가로 필요하다.

1. Gateway: Telegram/Web/CLI 입력 수신
2. Session Manager: 대화방/사용자/에이전트별 맥락 유지
3. Agent Runner: Agent Card를 프롬프트와 실행 계획으로 변환
4. Model Adapter: LLM 호출
5. Tool Gateway: 권한 검사 후 도구 실행
6. Verifier Runner: 결과 평가
7. Experience Recorder: 평가 결과를 경험 로그에 기록

## 최소 아키텍처

```text
Telegram / Web UI / CLI
  ↓
Gateway
  ↓
Session Manager
  ↓
Agent Runner
  ↓
Model Adapter
  ↓
Tool Gateway
  ↓
Verifier Runner
  ↓
Experience Store + Lesson Store + Promotion Policy
```

## 단계별 구현

### Phase 1: run-task CLI

목표: 아래 명령으로 research-worker가 실제 task를 수행하게 만든다.

```bash
agent-org run-task --agent-id research-worker --task "Team Topologies 공식 자료 찾아서 요약해줘"
```

구현 파일:

- `src/agent_org_runtime/runner.py`
- `src/agent_org_runtime/prompting.py`
- `src/agent_org_runtime/model_adapter.py`
- `tests/test_runner.py`

검증:

- Agent Card가 prompt에 반영되는지 테스트
- 권한 없는 도구 요청이 막히는지 테스트
- 작업 결과가 Experience Store에 기록되는지 테스트

### Phase 2: Verifier Runner

목표: 결과물을 rubric으로 평가하고 자동으로 성공/실패를 기록한다.

구현 파일:

- `src/agent_org_runtime/verifier.py`
- `tests/test_verifier.py`

### Phase 3: Local Web Harness

목표: 브라우저에서 research-worker와 직접 대화한다.

추천 스택:

- FastAPI
- SQLite
- Server-Sent Events 또는 일반 JSON polling
- Jinja/HTML 또는 작은 React UI

### Phase 4: Telegram Direct Bot

목표: Hermes를 거치지 않고 별도 Telegram bot으로 agent-org-runtime을 호출한다.

주의:

- Bot token은 `.env`에만 저장
- 사용자 allowlist 필요
- 도구 실행은 반드시 Tool Gateway를 거침

### Phase 5: Agent Factory

목표: senior/lead agent가 자기 업무를 분해해 하위 Agent Card 초안을 생성한다.

승격 조건:

- 충분한 작업 수
- 높은 성공률
- 정책 위반 0회
- 실패를 lesson으로 전환한 기록

## 구현 원칙

- 생성과 검증은 분리한다.
- 에이전트가 도구를 직접 호출하지 않는다.
- 모든 작업 결과는 Experience Store에 남긴다.
- 실패는 Lesson Package로 변환한다.
- 처음에는 research-worker 하나만 끝까지 작동시킨다.
