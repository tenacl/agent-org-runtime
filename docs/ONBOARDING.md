# Onboarding

## 1. 요구 사항

- Python 3.11+
- pytest
- PyYAML

현재 Hermes 환경에서는 `PYTHONPATH=src pytest -q`로 바로 검증했습니다.

## 2. 프로젝트 구조

```text
agent-org-runtime/
  examples/agents/research.yaml
  src/agent_org_runtime/
    models.py
    registry.py
    experience.py
    promotion.py
    lesson.py
    training.py
    cli.py
  tests/test_agent_org_runtime.py
```

## 3. 작업 흐름

1. `examples/agents/*.yaml`에 Agent Card를 정의한다.
2. CLI 또는 코드로 작업 결과를 Experience Store에 기록한다.
3. Promotion Policy가 승격 가능 여부를 평가한다.
4. 실패는 Lesson Package로 저장한다.
5. Lesson Package는 다음 Student Agent의 규칙/예시/평가셋으로 사용한다.

## 4. 좋은 다음 단계

- Agent Factory 스키마 추가
- Verifier rubric runner 추가
- Agent Card validation 강화
- 승격 후 새 Agent Card를 생성하는 `promote` 명령 추가
