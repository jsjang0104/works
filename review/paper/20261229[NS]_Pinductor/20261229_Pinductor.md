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

## Particle

- Particle Filter를 왜 사용하는가?
    - Particle이란?: 가능한 하나의 숨겨진 상태 하나를 샘플링하는 것
    - 예시: s_n 각각이 하나의 가능한 세계인 것. 이 particle들을 모아서 belief distribution을 근사하는 것 
        - particle s_1 : 로봇 위치 (1,2), 열쇠 위치 (3,4), 문 상태 잠김
        - particle s_2 : 로봇 위치 (1,2), 열쇠 위치 (5,1), 문 상태 열림
        - particle s_3 : 로봇 위치 (3,4), 열쇠 위치 (3,2), 문 상태 열림
    - 이 때 Particle은 구체적인 상태값 (concrete)을 가져도 상태를 변화시키는 *Transition Model*은 deterministic 할 수도, stochastic 할 수도 있음

- Particle을 어떻게 업데이트하는가?
    - 각 Particle에서 동일한 행동을 시뮬레이션함
    - 이 때 각 행동 1,2,3 별 결과의 '실제 관측과의 일치도'를 측정
    - 만약 particle 1,2,3 중 1이 실제 관측과 매우 일치하고, 나머지가 중간 또는 낮음이면 --> particle 1의 가중치를 높이고 2,3의 가중치를 낮춤
    - 이러한 과정을 반복하면 실제 상ㄹ태에 가까운 particle들이 높은 확률을 갖게 됨

## Distance Kernal은 왜 등장하는가?

- LLM이 코드로 작성한 observation model은 대체로 deterministic함
- 근데 실제 관측과 예측 관측이 조금이라도 다르면 가중치를 0으로 만들어 버림 (아래 예시에서 불합리함) 
    - 100칸 중 100칸 일치 -> 가중치 1
    - 100칸 중 90칸 일치 -> 가중치 0
    - 100칸 중 0칸 일치 -> 가중치 0
- 따라서 Pinductor에서는 얼마나 비슷한지에 따라 부분 점수를 부여함

![alt text](<Screenshot 2026-12-29 at 2.41.37 PM.png>)
