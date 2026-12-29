# Learning POMDP World Models from Observations with Language-Model Priors

- **저자**: Valentin Six*, Frederik Panse*, Mathis Fajeau*, Lancelot Da Costa*, Mridul Sharma †, Alfonso Amayuelas †, Tim Z. Xiao, David Hyland,
Philipp Hennig, Bernhard Schölkopf
- **arXiv**: https://arxiv.org/pdf/2605.13740
- **Submission Date**: Nov 2026
---

[AI 보조] 논문 요약

## 논문의 핵심 아이디어
사람이 그렇듯, LLM 역시 사전학습을 통해 세상에 대한 지식 (예: 열쇠라는 물건은 일반적으로 잠긴 문을 여는데 사용됨)을 갖고 있음 --> 이를 활용하면 적은 경험만으로도 World Model을 학습할 수 있음

## Belief State란? 
- 현재 실제 상태가 무엇인지에 대한 확률분포
    - 새로운 관측이 들어오면 이 확률분포를 업데이트
    - 쉽게 말하면: 지금까지 내가 관측한 것과 수행한 행동을 고려했을 때, 현재 상태가 s일 확률은 얼마인가?

## Pinductor가 POMDP에서 학습하는 핵심 요소
- 이 네 가지를 합쳐서 수식으로 나타낸게 Pinductor에서 말하는 World Model임. 이 내용을 실행 가능한 코드 (Python) 등으로 생성한다는 것
    1. ${{\rho}_0}$ - initial state distribution (처음에 열쇠가 어디에 배치되는가?)
    2. ${T}$ - transition model (앞으로 이동하면 상태가 어떻게 변하는가?)
    3. ${O}$ - observation model (이 위치에서는 무엇이 보이는가?)
    4. ${R}$ - reward model (어떤 행동과 상태 변화에서 보상을 받는가?)

![alt text](image.png)

## Pinductor vs POMDP Coder
1. POMDP Coder: 게임을 플레이하는 도중에는 전체 상태를 모르지만, 게임이 끝나면 정답 상태를 제공받음 -> 따라서 자신이 만든 모델이 실제 상태 변화를 정확하게 예측했는지 확인할 수 있음
2. Pinductor: 게임이 끝나도 실제 상태를 알려주지 않음 -> 따라서 자신이 만든 모델이 정확한지 직접적으로 비교할 방법이 없음 -> 그래서 **평가 기준을 바꿈**
    - 내가 만든 World Model이 실제로 관측한 결과를 얼마나 잘 설명할 수 있는가?
    - 이것을 평가하기 위하여 **Particle Fileter와 Belief-based Likelihood**를 도입

## Pinductor의 전체 구조
1. Generate - LLM이 환경 규칙을 추측
2. **Evaluate** - 만들어진 규칙이 실제 경험을 설명하는지 평가 (이 때 Particle Filter가 사용됨)
3. Refine - 틀린 부분을 LLM이 수정
4. Plan - 완성된 모델로 미래를 시뮬레이션하고 행동

## Particle Filter

- Particle은 누가 생성하는가?
    - LLM이 생성한 Code World Model에서 샘플링하는 것 (하나의 world model에 여러 particle들이 존재)

- Particle Filter를 왜 사용하는가?
    - Particle이란?: 가능한 하나의 숨겨진 상태 하나를 샘플링하는 것
    - 예시: s_n 각각이 하나의 가능한 세계인 것. 이 particle들을 모아서 belief distribution을 근사하는 것 
        - particle s_1 : 로봇 위치 (1,2), 열쇠 위치 (3,4), 문 상태 잠김
        - particle s_2 : 로봇 위치 (1,2), 열쇠 위치 (5,1), 문 상태 열림
        - particle s_3 : 로봇 위치 (3,4), 열쇠 위치 (3,2), 문 상태 열림
    - 이 때 Particle은 구체적인 상태값 (concrete)을 가져도 상태를 변화시키는 *Transition Model*은 deterministic 할 수도, stochastic 할 수도 있음

- Particle을 어떻게 업데이트하는가?
    - 각 Particle에서 동일한 행동을 시뮬레이션함
    - 이 때 각 행동 1,2,3 별 결과의 '실제 관측과의 일치도'를 측정 (아래 섹션의 Distance Kernal 사용)
    - 만약 particle 1,2,3 중 1이 실제 관측과 매우 일치하고, 나머지가 중간 또는 낮음이면 --> particle 1의 가중치를 높이고 2,3의 가중치를 낮춤
    - 이러한 과정을 반복하면 실제 상ㄹ태에 가까운 particle들이 높은 확률을 갖게 됨

## Distance Kernal은 왜 등장하는가?

- LLM이 코드로 작성한 observation model은 대체로 deterministic함. 근데 실제 관측과 예측 관측이 조금이라도 다르면 가중치를 0으로 만들어 버림 (아래 예시에서 불합리함) 
    - 100칸 중 100칸 일치 -> 가중치 1
    - 100칸 중 90칸 일치 -> 가중치 0
    - 100칸 중 0칸 일치 -> 가중치 0
- 따라서 Pinductor에서는 얼마나 비슷한지에 따라 부분 점수를 부여함

![alt text](<Screenshot 2026-12-29 at 2.41.37 PM.png>)

- 거리 함수인 Distance Kernal은 연구자가 환경별로 직접 설계

- Distance Kernal (Pinductor) vs KL Divergence
    - 비교 대상: 두 관측값 vs 두 확률 분포
    - 목적: 유사도 측정 vs 분포 간 차이 측정
    - 동일할 때: 1 vs 0
    - 차이가 커지면: 0에 가까워짐 vs 커짐
    - 논문에서의 역할: Particle 가중치 계산 vs 논문에서 사용하지 않음

- MiniGrid 에서는 다음 세 가지를 비교하여 거리를 계산함
    1. 보이는 격자 구조
    2. 에이전트가 바라보는 방향
    3. 현재 들고 있는 물체

## World Model 점수 계산

1. 관측이 얼마나 그럴듯 한가? - 특정 상태에서 행동했을 때 실제 관측이 나타날 가능성을 계산

![alt text](image-1.png)

2. 가능한 상태들 종합 - 실제 상태를 모르기 때문에, 업데이트된 Belief를 기준으로 가중평균을 구함

![alt text](image-2.png)

3. 전체 경험에 대해서 - 각 경험의 모든 시점에서의 점수를 누적하고, 경험별 평균을 구함

![alt text](<Screenshot 2026-12-29 at 3.13.10 PM.png>)

4. 전체 수식 
    - 이 World Model이 스스로 추론한 상태들을 바탕으로 실제 관측 기록을 얼마나 잘 설명하는가?
    - 이 식은 정확한 marginal likelihood와 구별되는, posterior belief 기반의 평가 목적함수임
    - 여기서의 L은 *Expected Log-Likelihood Score*
    - 여기서 일반적인 Loss로 바꾸려면 음수를 붙이면 되고, GD가 아닌 **LLM이 World Model 코드를 반복적으로 수정하면서 이 점수를 최대화 하는 것**

![alt text](image-3.png)

## LLM은 어떻게 코드를 개선하는가?

- Pinductor가 피드백으로 제공하는 정보
    1. 기존에 생성한 코드
    2. Likelihood 점수 (위의 Expected Log-Likelihood Score)
    3. 코드 실행 오류
    4. 예측 관측과 실제 관측의 차이가 큰 사례
    5. 보상 및 종료 조건 예측 오류
    6. 후보 모델 간 의견이 갈리는 사례
        - 예를 들어 여러 후보 World Model A,B,C,D에서 **열쇠를 들고 문을 열었을 때** 다음과 같은 결과가 나타남
            1. 문이 열림
            2. 문이 열리고 열쇠가 사라짐
            3. 문이 열리지 않음
        - 이와 같이 모델들의 예측이 서로 다르면 해당 규칙에 불확실성이 큰 것 -> 이를 Vote Entrophy로 측정해서 LLM이 재검토할 수 있도록 전달함
        - 또한 어떤 후보 World Model을 추가로 수정할지 선택하기도
- 이러한 반복적인 코드 개선 과정을 Refinement-by-Execution (REx)라고 부름

## Planning은 누가 하는가?

- Pinductor에서의 각 모듈의 역할
    1. LLM: 환경의 규칙을 코드로 작성하고 수정
    2. World Model: 행동에 따른 미래 상태와 관측 예측
    3. Particle Filter: 현재 숨겨진 상태 추론
    4. Planner: 어떤 행동을 수행할지 결정

- Pinductor의 Planner: 기존 POMDP Coder 연구에서 사용한 Belief-space Planner 사용 (A* 기반)
    - A*란?: 출발점에서 목적지까지 최소 비용 경로를 찾는 탐색 알고리즘

## 실험 결과

- 실험 환경: 
    - MiniGrid (Empty, Corners, Lava, Unlock, Four Rooms), Blocks World (블록 재배치), MineSweeper (Easy, Medium, Hard)
    - 사용 LLM: Qwen 3.6 Plus
![alt text](image-4.png)

- 주요 결과
    1. Pinductor는 POMDP Coder보다 **적은 정보**를 제공받으면서 여러 환경에서 **비슷한 성능**을 달성
    2. Sample Efficiency가 높음 (온라인 에피소드 기준)
        - Pinductor: 3 episodes
        - POMDP Coder: 3 episodes
        - DreamerV3, PPO-GRU: 1000 episodes
    3. LLM의 사전 지식만으로는 충분하지 않음. 실제 데이터를 이용한 반복적인 평가와 수정 과정이 상당히 중요하다는 결과. (LLM이 한 번 생성한 모델 vs 전체 pinductor)
        - Lava: 8% -> 83%
        - Four Rooms: 5% -> 80%
        - Unlock: 11% -> 53%

## 논문의 한계점

- Symbolic State Schema - 상태를 어떤 변수로 표현할지는 사람이 미리 제공
- Hand-designed Distance - 관측 간 거리 함수를 환경별로 직접 설계
- Particle Degeneracy - 상태 공간이 커지면 일부 Particle에 가중치가 집중
- Identifiability - 관측되지 않은 규칙을 정확하게 학습하기 어려움
- Continous Environment - 연속적인 상태 공간에서 충분히 검증되지 않음
- Long-horizon Planning - 장기 계획 문제에서 추론 및 탐색의 한계 발생