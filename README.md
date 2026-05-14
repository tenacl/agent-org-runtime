# Agent Org Runtime MVP

에이전트 조직을 “프롬프트 모음”이 아니라 **승격 기준, 경험 로그, Lesson Pack, 검증 가능한 교육 루프**로 다루기 위한 최소 런타임입니다.

## 현재 MVP 범위

- YAML 기반 Agent Card 로딩
- SQLite 기반 Experience Store
- Promotion Policy 평가
- 실패 사례를 Lesson Package + Eval Case로 저장
- CLI로 에이전트 조회, 작업 결과 기록, 승격 평가, 레슨 생성
- `run-task`로 Agent Card 기반 작업 패킷 생성 및 Experience Store 자동 기록
- Model Adapter로 `local` deterministic backend 또는 `command` backend 연결

## 빠른 실행

```bash
cd /Users/taikhan/Documents/hermes-vault/tasks/agent-org-runtime
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'

python -m agent_org_runtime.cli list-agents
python -m agent_org_runtime.cli run-task --agent-id research-worker --task "Team Topologies 공식 자료를 찾아 요약 준비해줘"
python -m agent_org_runtime.cli run-task \
  --agent-id research-worker \
  --task "커맨드 어댑터 smoke test" \
  --model-adapter command \
  --model-command 'python3.11 -c "import sys; print(sys.stdin.read().splitlines()[-1])"'

python -m agent_org_runtime.cli record-result --agent-id research-worker --task-id t1 --success --verifier-score 0.95 --revision-loops 1
python -m agent_org_runtime.cli record-result --agent-id research-worker --task-id t2 --success --verifier-score 0.95 --revision-loops 1
python -m agent_org_runtime.cli record-result --agent-id research-worker --task-id t3 --success --verifier-score 0.95 --revision-loops 1
python -m agent_org_runtime.cli evaluate-promotion --agent-id research-worker
```

## 테스트

```bash
source .venv/bin/activate
python -m pytest -q
```

## 핵심 개념

- **Agent Card**: 역할, 책임, 도구, 권한, 승격 기준
- **Experience Store**: 작업 결과, 검증 점수, 수정 루프, 정책 위반 로그
- **Promotion Policy**: 감으로 승격하지 않고 evidence threshold로 판단
- **Lesson Package**: 실패를 rule/example/rubric/eval case로 바꾼 교육 단위
- **Training Loop**: Teacher → Student → Verifier → Lesson Store로 이어지는 피드백 루프
- **Model Adapter**: Agent Runner와 실제 모델 backend 사이의 교체 가능한 경계. 현재 `local`과 `command`를 지원

## 아직 제외

- 특정 상용 LLM API 직접 연동
- 자동 하위 에이전트 생성
- 복잡한 DAG 워크플로
- 웹 UI
- 장기 자율 실행

이 MVP는 먼저 “승격과 교육을 데이터 구조로 고정하는 것”에 집중합니다.
