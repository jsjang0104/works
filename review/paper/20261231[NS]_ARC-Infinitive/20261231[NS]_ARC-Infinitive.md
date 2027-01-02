# ARC-Infinitive: Automating the Design of Recursively Growing Intelligence Tests

- AI-assisted review (Astra 6.3 Pro)

---
- **저자**: Seungju Back, Kang-il Lee, Sungjin Ahn
- **arXiv**:
- **Submission Date**: Sep. 2026
---

## 1. 한 줄 요약
AI가 과거에 학습한 개념을 재사용하여 점점 더 복잡한 개념을 학습할 수 있는지 평가하기 위한 벤치마크를 자동 생성하는 프레임워크

## 2. 연구 배경 

- 인간 지능의 특징
    - 이미 획득한 개념을 활용하여 새로운 개념을 학습하고, 그렇게 학습한 개념을 또 다시 새로운 개념의 구성 요소로 활용
    - 예시: 어린아이가 수학을 배울 때 숫자 -> 덧셈 -> 곱셈 -> 거듭제곱 ... 순서로 학습. 곱셈, 거듭제곱 등을 배울 때 숫자가 뭔지 처음부터 다시 학습하지 않음
    - 저자들은 이러한 능력이 인간 지능의 중요한 특징이라고 여김

- Conceptual Bootstrapping이란? 
    - 학습한 개념을 다른 개념을 직접 구성하는데 사용하는 과정
    - AI의 Coneptual Bootstrapping을 **평가**한다면 **오늘 학습한 지식이 내일 새로운 문제를 학습하는데 얼마나 도움이 되는가**라는 질문을 할 줄 알아야 함

## 3. 연구의 필요성

- ARC란?
    - Abstraction and Reasoning Corpus: 추상화 및 추론 능력 평가 벤치마크
    - 입력과 출력의 예시 몇개를 보여주고, 새로운 입력에 대해 어떤 출력이 나와야하는지 예측하는 것
    - 이 때 다음과 같은 능력이 필요함
        1. 물체 인식
        2. 색상 및 위치 인식
        3. 패턴 발견
        4. 규칙 추론
        5. 추상화
        6. 새로운 입력에 대한 일반화

- 기존 ARC의 문제점: 문제가 대체적으로 능력에 대해 독립적임
    - 예시: Task 1에서는 물체 오른쪽 이동 규칙 추론이 필요하고, Task 2에서는 특정 색상 제거 규칙이 필요할 때 서로 의존 관계가 없음 (Task 1에서 해결한 지식이 Task 2를 해결하는 데 반드시 필요하지 X)
    - 기존 ARC에서는 다음과 같은 항목 평가가 어려움: 
        - 앞에서 배운 개념을 기억하는가?
        - 그 개념을 새로운 상황에 적용하는가?
        - 기존 개념들을 조합해 새로운 개념을 형성하는가?
        - 획득한 개념이 많아져도 지식을 효율적으로 관리하는가

- 기존 연구들의 한계
    1. ARC-AGI
        - 독립적인 추론 문제
        - 문제 사이의 개념적 의존 관계 부족
    2. ARC-AGI-3
        - 게임 내부에서 여러 레벨을 경험하며 학습
        - 게임들이 고정되어 있고, 게임 간 개념의 누적이 제한적
    3. Procedural Generation
        - 알고리즘으로 다수의 문제 생성
        - 생성되는 문제들이 서로 독립적일 수 있음
    4. Continual Learning
        - 순차적인 학습과 망각 측정
        - 이후 개념이 이전 개념으로 구성되도록 설계된다는 보장이 없음
    5. Open-ended Environment Design
        - 지속적인 환경 및 난이도 생성
        - 새로운 환경의 개념적 연속성이 보장되지 않음

## 4. ARC-Infinitive의 핵심 아이디어

- 핵심 RQ: Task A에서 획득한 개념 덕분에 Task B의 새로운 개념을 더 잘 학습할 수 있는가?

- 이 논문에서의 ARC = Abstraction and Reasoning Continuum

- 이 논문의 Framework에서 사용하는 용어들의 의미  
    1. World (${W}$): 특정 규칙들이 존재하는 하나의 환경
    2. Worldline (${L}$): 여러 World가 순차적으로 연결된 전체 환경의 흐름
    3. Age (${t}$): Worldline에서 해당 World가 위치한 단계
    4. Seed World (${W_0}$): 최초의 환경
    5. Operation: 환경에서 작동하는 개별 연산 또는 규칙
    6. Operation Library: 환경의 연산들을 모아 놓은 조합
    7. Task Program: 여러 연산을 조합해 하나의 입력을 출력으로 변환하는 프로그램
    8. Designer: 다음 World를 생성하는 agent system
    9. Learner: 생성된 환경을 학습하고 문제를 푸는 에이전트
    10. Growth Intent: 다음 환경에서 어떤 개념을 발전시킬지 정한 계획

### 4.1 World와 Worldline

${L = (W_0 , W_1 , ... , W_T)}$

- 각 t (age)의 world는 이전 world에 존재하던 개념을 기반으로 생성됨 (W_5 생성시 W_0 부터 W_4 정보 활용)

- 중요한 특징: Designer는 Learner의 score/behavior를 관찰하지 **않음** -> 특정 Learner가 잘하는 문제를 피하거나 실력에 맞춰 난이도를 조절하는 방식이 아님

### 4.2 Worldline은 어떻게 성장하는가

- 예시
    1. Age 1 - support
        - 물체를 받치고 있는 선반이 있음
        - 선반이 있음 -> 물체는 안떨어짐
        - 선반이 없음 -> 물체가 떨어지다가 바닥이나 다른 물체를 만나면 멈춤
        - Learner는 이를 관찰해서 지지와 낙하 개념 학습
    2. Age 2 - Contact
        - 물체를 특정 방향으로 밀면 이동
        - 다른 물체와 닿으면 이동이 중단
    3. Age 3 - Stack of Blocks
        - 여러 물체가 쌓여있을 때, 아래쪽에 있는 블록을 옆으로 밀어 제거하면 그 위에 있는 물체들이 떨어질 수 있음
        - 이 문제는 Age 1의 Support와 Age 2의 Contact 개념을 조합 
        - 추가 되는 개념: 지지 관계의 연쇄 작용 -> 물체 A가 B를 지지하고, B가 C를 지지하고 있다면 A 제거시 B,C가 둘 다 함께 떨어짐

- 이후 물체의 종류가 달라져도 이전 Age에서 학습한 추상적인 규칙 (예를 들면 push_until_contact())이 유지됨 -> Conceptual Bootstrapping

## 5. World의 수학적 구성

하나의 World는 다음과 같이 구성됨: ${W = (G, D_{train}, D_{test})}$

- G: Operation library
- D_train: 학습에 사용할 입출력 관찰 데이터
- D_test: 학습한 개념을 평가하는 문제

### 5.1 Operation Library G

${G = \{f_1, f_2, ... , f_K\}}$

- 각 f_i는 환경에서 사용되는 하나의 연산 (예시: f_move, f_rotate 등). G는 사용할 수 있는 f들의 모음
- 새로운 World에서는 이전 환경의 연산을 불러와서 사용할 수 있음 (예시: f_open(x) = f_rotate(x))
- Learner에게는 이 G가 직접 주어지지는 않음

### 5.2 Task Program z

- 각 World에 존재하는 Operation들을 조합해서 하나의 문제, 즉 Task Program z를 만들 수 있음
- 예를 들어 물체를 오른쪽으로 이동시키고, 그 다음 빨간색으로 변경하는 task program z는
    - $(f_{red} \circ f_{right}) = z $
    - $z(x) = f_{red} (f_{right}(x)) $
    - 즉 먼저 물체를 오른쪽으로 이동시키고 그 다음 빨간색으로 변경하는 프로그램

### 5.3 Training Set

- Learner에게 여러 개의 입력과 출력 쌍 제공
- 중요: 각각의 학습 데이터가 서로 다른 Task Program을 제공해도 됨
- 입,출력만 보고 이 환경에서는 어떠한 연산들이 존재하는지 추론해야함

### 5.4 Test Set