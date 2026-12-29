# Learning POMDP World Models from Observations with Language-Model Priors
- **저자**: Valentin Six*, Frederik Panse*, Mathis Fajeau*, Lancelot Da Costa*, Mridul Sharma †, Alfonso Amayuelas †, Tim Z. Xiao, David Hyland,
Philipp Hennig, Bernhard Schölkopf
- **arXiv**: https://arxiv.org/pdf/2605.13740
- **Submission Date**: Nov 2026
---
## AI 보조 논문 미리 읽기

- 논문의 핵심 아이디어: 사람이 그렇듯, LLM 역시 사전학습을 통해 세상에 대한 지식 (예: 열쇠라는 물건은 일반적으로 잠긴 문을 여는데 사용됨)을 갖고 있음 --> 이를 활용하면 적은 경험만으로도 World Model을 학습할 수 있음

- Belief State란?: 현재 실제 상태가 무엇인지에 대한 확률분포
    - 새로운 관측이 들어오면 이 확률분포를 업데이트
    - 쉽게 말하면: 지금까지 내가 관측한 것과 수행한 행동을 고려했을 때, 현재 상태가 s일 확률은 얼마인가?

- Pinductor가 POMDP에서 학습하는 핵심 요소
    1. ${{\rho}_0}$ - initial state distribution (처음에 열쇠가 어디에 배치되는가?)
    2. ${T}$ - transition model (앞으로 이동하면 상태가 어떻게 변하는가?)
    3. ${O}$ - observation model (이 위치에서는 무엇이 보이는가?)
    4. ${R}$ - reward model (어떤 행동과 상태 변화에서 보상을 받는가?)

- Pinductor vs POMDP Coder

## 논문 요약

- 한 줄 요약:

### 1. Introduction

### 2. Related Work

### 3. Background on POMDPs

### 4. Methodology

#### 4.1 Problem formulation

#### 4.2 Model proposal

#### 4.3 Belief-based model evaluation

#### 4.4 Feedback and refinement

#### 4.5 Planning and online interaction

### 5. Experiments

#### 5.1 Experimental setup

#### 5.2 Main results

### 6. Conclusions and Limitations
