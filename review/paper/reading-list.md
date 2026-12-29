# World Model Reading List

- list made by Goose
- 아래 설명 텍스트는 GPT 6.1 Sol 생성

## World Models and Model-based RL
- [x] 1805 - World Models 
  - unsupervised learning으로 environment의 spatial·temporal representation을 압축하고, 이를 이용하는 작은 policy를 학습한다. world model이 생성한 imagined environment 안에서 policy를 학습한 뒤 실제 environment로 옮길 수 있음을 보인다. [원문](https://arxiv.org/abs/1803.10122)

- [ ] 1811 - PlaNet @@ Learning Latent Dynamics for Planning from Pixels
  - pixel observation에서 deterministic·stochastic transition을 결합한 latent dynamics model을 학습하고, latent space에서 online planning으로 action을 선택한다. latent overshooting으로 multi-step prediction을 개선해 적은 environment interaction으로 continuous control을 해결한다. [원문](https://arxiv.org/abs/1811.04551)

- [x] 1912 - Dreamer @@ Dream to Control Learning Behaviors by Latent Imagination
  - image observation에서 world model을 학습하고, latent space에서 imagined trajectory를 생성해 long-horizon behavior를 학습한다. learned state value의 analytic gradient를 imagined trajectory를 통해 전달해 policy를 효율적으로 개선한다. [원문](https://arxiv.org/abs/1912.01603)

- [ ] 2010 - **DreamerV2** @@ Mastering Atari with Discrete World Models
  - discrete representation을 사용하는 world model을 policy와 별도로 학습하고, compact latent space의 prediction만으로 behavior를 학습한다. 이를 통해 Atari에서도 imagination으로 학습한 policy가 human-level performance에 도달하도록 한다. [원문](https://arxiv.org/abs/2010.02193)

- [ ] 2202 - TSSM @@ Reinforcement Learning with Transformer World Models
  - RNN 기반 world model의 long-range memory 한계를 다루기 위해 Transformer State-Space Model로 dynamics를 예측한다. 이 world model을 transformer-based policy와 공유하는 TransDreamer를 구성해 memory-based reasoning이 필요한 visual RL task를 해결한다. [원문](https://arxiv.org/abs/2202.09481)

- [ ] 2203 - TD-MPC @@ Temporal Difference Learning for Model Predictive Control
  - long-horizon planning의 비용을 줄이기 위해 task-oriented latent dynamics model로 short-horizon trajectory를 최적화하고, terminal value function으로 그 이후의 return을 추정한다. 두 model을 temporal difference learning으로 함께 학습해 model-based planning과 model-free value learning을 결합한다. [원문](https://arxiv.org/abs/2203.04955)

- [ ] 2206 - MWM @@ Masked World Models for Visual Control
  - 작은 object와 robot의 interaction을 더 정확히 모델링하기 위해 visual representation learning과 dynamics learning을 분리한다. masked convolutional feature에서 pixel을 복원하는 ViT autoencoder에 reward prediction objective를 더하고, 그 representation 위에서 latent dynamics model을 학습한다. [원문](https://arxiv.org/abs/2206.14244)

- [ ] 2209 - **IRIS** @@ Transformers are Sample Efficient World Models
  - 적은 environment interaction으로도 장기간 정확한 imagination을 제공하도록 discrete autoencoder와 autoregressive Transformer를 결합한 world model을 학습한다. agent는 이 world model 안에서 behavior를 학습해 Atari 100k의 sample efficiency를 높인다. [원문](https://arxiv.org/abs/2209.00588)

- [ ] 2210 - Transformer-Based World Models Are Happy With 100k Interactions
  - latent state·action·reward를 함께 입력받는 autoregressive Transformer-XL world model로 long-term dependency를 학습한다. world model이 생성한 imagined experience로 policy를 학습해 Atari 100k에서 sample efficiency를 높인다. [원문](https://arxiv.org/abs/2303.07109)

- [ ] 2210 - TECO @@ Temporally Consistent Video Transformer for Long-Term Video Prediction
  - 화면 밖으로 나갔다 돌아온 scene이 달라지는 temporal inconsistency를 줄이기 위해 long-term video prediction을 다룬다. input sequence를 적은 embedding으로 압축한 뒤 temporal transformer와 spatial MaskGit으로 확장해 long-term consistency와 sampling efficiency를 개선한다. [원문](https://arxiv.org/abs/2210.02396)

- [ ] 2301 - **DreamerV3** @@ Mastering Diverse Domains through World Models
  - world model에서 future scenario를 imagination하며 behavior를 개선하되, normalization·balancing·transformation으로 다양한 domain에서 학습을 안정화한다. task별 tuning 없이 single configuration으로 150개 이상의 task를 해결하는 general RL algorithm을 제안한다. [원문](https://arxiv.org/abs/2301.04104)

- [ ] 2311 - S4WM @@ Facing Off World Model Backbones: RNNs, Transformers, and S4
  - partial observability에서 필요한 long-term memory를 위해 parallelizable S4 계열 SSM과 latent variable modeling을 결합한 S4WM을 제안한다. RNN·Transformer·S4 world model을 비교하며 long-term imagination과 memory-based reasoning에서의 성능 및 학습 효율을 평가한다. [원문](https://arxiv.org/abs/2307.02064)

- [ ] 2509 - **DreamerV4** @@ Training Agents Inside of Scalable World Models
  - 복잡한 object interaction을 정확하고 빠르게 예측하도록 shortcut forcing과 효율적인 transformer architecture를 사용하는 world model을 학습한다. unlabeled video와 소량의 action-labeled data로 world model을 구축하고, offline data에서 얻은 imagination 안에서 RL로 Minecraft의 long-horizon task를 해결한다. [원문](https://arxiv.org/abs/2509.24527)

## LLM-based World Models
- [X] 2210 - **ReAct** @@ Synergizing Reasoning and Acting in Language Models
  - LLM이 reasoning trace와 task-specific action을 번갈아 생성하도록 해 reasoning과 environment interaction을 연결한다. action으로 얻은 external information을 바탕으로 plan을 갱신하고 failure에 대응해 hallucination과 error propagation을 줄인다. [원문](https://arxiv.org/abs/2210.03629)

- [ ] 2302 - DEPS @@ Describe, Explain, Plan and Select_ Interactive Planning with Large Language Models Enables Open-World Multi-Task Agents
  - open-world task의 long-horizon plan을 execution description과 failure에 대한 self-explanation으로 수정하는 interactive planning을 제안한다. trainable goal selector가 예상 completion step에 따라 parallel subgoal의 순서를 정해 agent가 실행할 수 있는 plan을 만든다. [원문](https://arxiv.org/abs/2302.01560)

- [ ] 2311 - JARVIS-1 @@ JARVIS-1_ Open-World Multi-task Agents with Memory-Augmented Multimodal Language Models
  - pre-trained multimodal language model로 visual observation과 instruction을 plan으로 변환하고, goal-conditioned controller가 이를 실행하는 Minecraft agent를 구성한다. multimodal memory에 실제 survival experience를 축적해 prior knowledge와 경험을 함께 사용하는 planning을 지원한다. [원문](https://arxiv.org/abs/2311.05997)

- [ ] 2312 - MP5 @@ A Multi-modal Open-ended Embodied System in Minecraft via Active Perception
  - long-horizon open-world task를 feasible subgoal로 분해하고, 현재 상황을 반영하는 planning과 embodied action control을 결합한다. MLLM 기반 functional module들이 goal-conditioned active perception과 지속적으로 정보를 주고받아 context-dependent·process-dependent task를 수행한다. [원문](https://arxiv.org/abs/2312.07472)

- [ ] 2407 - DiVE @@ Enhancing Agent Learning through World Dynamics Modeling
  - LLM의 prior knowledge와 실제 environment dynamics 사이의 gap을 줄이기 위해 소량의 demonstration에서 world dynamics를 발견하고 검증한다. Discover·Verify·Evolve 단계를 통해 부정확한 dynamics를 걸러내고 현재 상황에 맞는 지식으로 확장해 decision-making을 개선한다. [원문](https://arxiv.org/abs/2407.17695)

- [ ] 2410 - **WALL-E** @@ World Alignment by Rule Learning Improves World Model-based LLM Agents
  - LLM의 prediction과 실제 exploration trajectory를 비교해 environment-specific rule을 gradient-free로 생성·수정·제거한다. LLM과 learned rule을 결합한 aligned world model에서 model-predictive control로 look-ahead action을 최적화한다. [원문](https://arxiv.org/abs/2410.07484)

- [ ] 2504 - **WALL-E 2.0** @@ World Alignment by NeuroSymbolic Learning improves World Model-based LLM Agents
  - exploration trajectory에서 action rule·knowledge graph·scene graph를 추출하고 executable code로 변환해 LLM world model을 environment dynamics에 맞춘다. 이렇게 구성한 neurosymbolic world model과 LLM planner를 model-predictive control로 연결해 추가 training이나 RL 없이 look-ahead action을 개선한다. [원문](https://arxiv.org/abs/2504.15785)

## Neuro-Symbolic World Models
- [ ] 2305 - Voyager @@ Voyager_ An Open-Ended Embodied Agent with Large Language Models
  - automatic curriculum·skill library·iterative prompting으로 Minecraft에서 skill을 executable code로 축적한다. environment feedback을 받아 code를 수정하고 기존 skill을 조합하며 lifelong learning을 수행한다. [원문](https://arxiv.org/html/2305.16291)

- [X] 2402 - **WorldCoder** @@ a Model-Based LLM Agent, Building World Models by Writing Code and Interacting with the Environment
  - LLM이 environment interaction을 설명하는 Python transition function과 reward function을 합성하고, planner가 이를 실행해 action을 선택한다. optimism under uncertainty로 goal-driven exploration을 유도하고 code 수정으로 transfer learning을 지원한다. [원문](https://arxiv.org/html/2402.12275)

- [X] 2503 - **TheoryCoder** @@ Synthesizing world models for bilevel planning
  - LLM이 학습한 low-level Python world model을 주어진 high-level PDDL abstraction과 연결해 bilevel planning을 수행한다. abstract subgoal로 search를 나누어 복잡한 task의 planning 비용을 줄이고 새 environment로 지식을 옮긴다. [원문](https://arxiv.org/html/2503.20124)

- [X] 2505 - **PoE-World** @@ Compositional World Modeling with Products of Programmatic Experts
  - monolithic program 대신 작은 programmatic experts를 exponentially-weighted product로 결합해 stochastic world model을 학습한다. 짧은 demonstration으로 복잡한 Atari dynamics를 추정하고, model-based planning과 새로운 레벨로의 generalization을 지원한다. [원문](https://arxiv.org/html/2505.10819)

- [X] 2505 - **POMDP Coder** @@ LLM-Guided Probabilistic Program Induction for POMDP Model Estimation
  - LLM을 prior로 사용해 initial state distribution·transition·observation·reward model을 짧은 probabilistic program으로 학습하고 belief-based planning에 활용한다. decision time에는 partial observability를 다루지만, 학습에는 post-hoc ground-truth state를 사용한다. [원문](https://arxiv.org/html/2505.02216)

- [ ] 2510 - One Life to Learn, Inferring Symbolic World Models for Stochastic Environments from Unguided Exploration
  - single episode의 unguided exploration에서 precondition-effect structure를 갖는 programmatic laws와 weight를 학습해 stochastic dynamics를 모델링한다. 관련 law만 활성화해 sparse observation에서도 학습하며, state ranking·state fidelity와 rollout으로 world model을 평가한다. [원문](https://arxiv.org/html/2510.12088)

- [ ] 2601 - CASSANDRA @@ Programmatic and Probabilistic Learning and Inference for Stochastic World Modeling
  - deterministic dynamics를 symbolic code로, cascading stochastic effects를 probabilistic graphical model로 표현해 하나의 world model로 결합한다. LLM prior와 observed trajectory로 code와 graphical structure를 개선해 사업 운영 environment의 prediction·planning을 지원한다. [원문](https://arxiv.org/html/2601.18620)

- [ ] 2602 - TheoryCoder2 @@ Learning Abstractions for Hierarchical Planning in Program-Synthesis Agents
  - TheoryCoder가 hand-coded abstraction에 의존하던 한계를 줄이기 위해 LLM의 in-context learning으로 high-level PDDL abstraction도 학습한다. 경험에서 얻은 abstraction을 low-level world model과 연결해 sample-efficient hierarchical planning과 generalization을 수행한다. [원문](https://arxiv.org/html/2602.00929)

- [X] 2605 - **Pinductor** @@ Learning POMDP World Models from Observations with Language-Model Priors
  - ground-truth hidden state 없이 observation–action–reward trajectory로 executable POMDP model을 학습한다. 후보 model이 추정한 belief와 distance-kernel likelihood로 설명력을 평가하고 LLM이 program을 반복 수정한다. [원문](https://arxiv.org/html/2605.13740)

- [X] 2611 - **ABC** @@ Abstract Beliefs for Code World Models
  - belief를 concrete state가 아닌 distribution으로 표현