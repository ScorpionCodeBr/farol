# Simulation results / Resultados das simulações

Version 0.1 — reproducible planning models, not field measurements.  
Versão 0.1 — modelos reproduzíveis de planejamento, não medições de campo.

Run / Execute:

```bash
python3 simulations/terrapnt_sim.py
python3 -m unittest discover -s tests -v
```

## Multilateration / Multilateração

2,000 Monte Carlo trials per scenario. Transmitters form a regular grid; the user is sampled inside the central cell; range noise is Gaussian with occasional positive multipath bias.

2.000 tentativas de Monte Carlo por cenário. Os transmissores formam uma grade regular; o usuário é sorteado dentro da célula central; o ruído de distância é gaussiano, com viés positivo ocasional de multipercurso.

| Scenario / Cenário | Median / Mediana | P80 | P95 |
|---|---:|---:|---:|
| Urban 5G / Urbano 5G | 13.28 m | 21.27 m | 30.89 m |
| Urban 4G / Urbano 4G | 42.33 m | 65.23 m | 91.94 m |
| Suburban mixed / Suburbano misto | 43.13 m | 69.70 m | 100.62 m |
| Sparse rural / Rural esparso | 91.37 m | 149.17 m | 201.42 m |
| Regional eLoran / eLoran regional | 8.48 m | 13.41 m | 19.30 m |

Interpretation: dense geometry and good measurements can support useful urban positioning; sparse geometry degrades quickly; regional eLoran can remain in the tens of metres under controlled noise. Real pilots must measure reflections, vegetation, terrain, interiors, antenna-coordinate errors, and calibration delays.

Interpretação: geometria densa e boas medições podem sustentar posicionamento urbano útil; geometria esparsa degrada rapidamente; eLoran regional pode permanecer na casa das dezenas de metros sob ruído controlado. Pilotos reais devem medir reflexões, vegetação, relevo, interiores, erros de coordenada das antenas e atrasos de calibração.

## Timing / Tempo

| Timing error / Erro de tempo | Equivalent range error / Erro de distância equivalente |
|---:|---:|
| 10 ns | 3.0 m |
| 100 ns | 30.0 m |
| 1 µs | 299.8 m |

Conclusion: independent synchronization and tested holdover are core requirements, not optional refinements.

Conclusão: sincronização independente e holdover testado são requisitos centrais, não refinamentos opcionais.

### Holdover duration / Duração do holdover

A constant drift of 1 ppb accumulates 1 ns of offset per second, so the time to exhaust a timing budget is budget ÷ drift. Ageing, temperature, and initial offset only shorten real holdover; this table is therefore optimistic, and declared holdover must be tested, not read off a datasheet.

Uma deriva constante de 1 ppb acumula 1 ns de desvio por segundo, logo o tempo para esgotar um orçamento de tempo é orçamento ÷ deriva. Envelhecimento, temperatura e desvio inicial só encurtam o holdover real; esta tabela é, portanto, otimista, e o holdover declarado precisa ser testado, não lido de uma ficha técnica.

| Drift / Deriva | 100 ns budget (~30 m) | 1 µs budget (~300 m) | 10 µs budget |
|---:|---:|---:|---:|
| 1 ppb | 0.028 h / 0,028 h | 0.278 h / 0,278 h | 2.778 h / 2,778 h |
| 0.1 ppb / 0,1 ppb | 0.278 h / 0,278 h | 2.778 h / 2,778 h | 27.778 h / 27,778 h |
| 0.01 ppb / 0,01 ppb | 2.778 h / 2,778 h | 27.778 h / 27,778 h | 277.778 h / 277,778 h |
| 0.001 ppb / 0,001 ppb | 27.778 h / 27,778 h | 277.778 h / 277,778 h | 2,777.778 h / 2.777,778 h |

Reading: even at 0.01 ppb, the 100 ns positioning-grade budget lasts under three hours, and only a 0.001 ppb-class reference holds it past a day. Holdover alone cannot keep time-difference positioning alive through a multi-day GNSS outage; continuous redistribution by fibre or eLoran, or round-trip methods that relax inter-station synchronization, are mandatory parts of the design, not upgrades.

Leitura: mesmo a 0,01 ppb, o orçamento de 100 ns, de grau de posicionamento, dura menos de três horas, e só uma referência da classe de 0,001 ppb o mantém além de um dia. Holdover sozinho não mantém posicionamento por diferença de tempo vivo durante uma interrupção de GNSS de vários dias; redistribuição contínua por fibra ou eLoran, ou métodos de ida e volta que relaxam a sincronização entre estações, são partes obrigatórias do desenho, não melhorias opcionais.

## eLoran station-count bound / Limite de estações eLoran

Assumptions: Brazil area 8,514,877 km²; effective radius 1,000 km; triple coverage; 70% packing efficiency.

Hipóteses: área do Brasil de 8.514.877 km²; raio efetivo de 1.000 km; tripla cobertura; eficiência de empacotamento de 70%.

Lower bound: **11.62 stations**. Coastline, borders, Amazonia, propagation over land, redundancy, access, and maintenance push a real design into the low tens. This calculation rejects “thousands of stations” rhetoric; it does not choose sites.

Limite inferior: **11,62 estações**. Litoral, fronteiras, Amazônia, propagação sobre solo, redundância, acesso e manutenção levam um projeto real para dezenas baixas. Este cálculo rejeita a retórica de “milhares de estações”; ele não escolhe sítios.

### Sensitivity / Sensibilidade

The headline bound depends on the effective radius actually achieved over Brazilian soil and on how many stations must be simultaneously receivable (triple coverage for a fix; quadruple so one station can fail without losing it). Same formula, 70% packing efficiency:

O limite principal depende do raio efetivo realmente alcançado sobre solo brasileiro e de quantas estações precisam ser recebíveis ao mesmo tempo (cobertura tripla para uma posição; quádrupla para uma estação poder falhar sem perder a posição). Mesma fórmula, eficiência de empacotamento de 70%:

| Effective radius / Raio efetivo | Triple coverage / Cobertura tripla | Quadruple coverage / Cobertura quádrupla |
|---:|---:|---:|
| 600 km | 32.27 / 32,27 | 43.02 / 43,02 |
| 800 km | 18.15 / 18,15 | 24.20 / 24,20 |
| 1,000 km / 1.000 km | 11.62 / 11,62 | 15.49 / 15,49 |
| 1,200 km / 1.200 km | 8.07 / 8,07 | 10.76 / 10,76 |

Reading: “low tens” holds across this whole range, but the pessimistic corner (600 km, quadruple) is already 43 stations before coastline, borders, and maintenance access. Which row Brazil is on is an empirical propagation question for the pilot, not a planning assumption to assert.

Leitura: “dezenas baixas” se mantém em toda essa faixa, mas o canto pessimista (600 km, cobertura quádrupla) já são 43 estações antes de litoral, fronteiras e acesso para manutenção. Em qual linha o Brasil está é uma questão empírica de propagação para o piloto medir, não uma premissa de planejamento para afirmar.

## Delivery sensitivity / Sensibilidade de entregas

Input: 438.9 million e-commerce orders per year, about 1.2 million per day. If daily delivery capacity falls for one day, delayed orders in that slice alone are approximately:

Entrada: 438,9 milhões de pedidos de comércio eletrônico por ano, cerca de 1,2 milhão por dia. Se a capacidade diária de entrega cair por um dia, os pedidos atrasados apenas nessa parcela são aproximadamente:

| Capacity loss / Perda de capacidade | Delayed orders / Pedidos atrasados |
|---:|---:|
| 10% | 120,247 |
| 25% | 300,616 |
| 50% | 601,233 |

This is a sensitivity calculation, not a forecast. It excludes food, medicine, industrial freight, fuel, postal services, field services, and passenger transport.

Este é um cálculo de sensibilidade, não uma previsão. Ele exclui comida, medicamentos, cargas industriais, combustíveis, correios, serviços de campo e transporte de passageiros.

## Pilot sample size / Tamanho de amostra dos pilotos

The plan's headline target — error up to 30 m at the 80th percentile — is the same statement as "at least 80% of fixes fall within 30 m". Estimating that share at 95% confidence (normal approximation, `z²·p·(1−p)/margin²` with `p = 0.80`) requires, per stratum (environment × device × time band):

A meta principal do plano — erro de até 30 m no percentil 80 — é a mesma afirmação que "pelo menos 80% das posições ficam dentro de 30 m". Estimar essa parcela com 95% de confiança (aproximação normal, `z²·p·(1−p)/margem²` com `p = 0,80`) exige, por estrato (ambiente × aparelho × faixa de horário):

| Margin / Margem | Independent fixes per stratum / Posições independentes por estrato |
|---:|---:|
| ±10 points / ±10 pontos | 62 |
| ±5 points / ±5 pontos | 246 |
| ±3 points / ±3 pontos | 683 |
| ±2 points / ±2 pontos | 1,537 / 1.537 |

Reading: a pilot that reports a percentile from a few dozen correlated fixes along one route has not measured the target; it has produced an anecdote with decimals. Consecutive fixes are correlated, so the effective sample is smaller than the raw count — measurements must be spread across routes, times, devices, and environments, reported per stratum, with strata, routes, and exclusion rules pre-registered before measuring.

Leitura: um piloto que divulga um percentil a partir de algumas dezenas de posições correlacionadas numa única rota não mediu a meta; produziu uma anedota com casas decimais. Posições consecutivas são correlacionadas, logo a amostra efetiva é menor que a contagem bruta — as medições devem ser espalhadas por rotas, horários, aparelhos e ambientes, divulgadas por estrato, com estratos, rotas e regras de exclusão pré-registrados antes de medir.

## Receiver clock bias / Viés do relógio do receptor

One-way timing measurements are pseudoranges: each is shifted by the same unknown amount, the receiver clock offset times the speed of light. The earlier multilateration table assumes true ranges, so this check isolates the bias: urban geometry (500 m grid, six nearest transmitters, 15 m range noise, no multipath), 2,000 trials, identical noisy trials at every bias. "Naive" treats pseudoranges as true ranges; "bias-estimating" solves for position plus the common bias, which needs at least four transmitters for a 2-D fix instead of three. Time-difference and round-trip methods cancel the same bias by construction.

Medições de tempo só de ida são pseudodistâncias: cada uma é deslocada pela mesma quantidade desconhecida, o desvio do relógio do receptor vezes a velocidade da luz. A tabela de multilateração anterior supõe distâncias verdadeiras, logo esta verificação isola o viés: geometria urbana (grade de 500 m, seis transmissores mais próximos, ruído de distância de 15 m, sem multipercurso), 2.000 tentativas, tentativas ruidosas idênticas em cada viés. "Ingênuo" trata pseudodistâncias como distâncias verdadeiras; "com viés estimado" resolve posição mais o viés comum, o que exige pelo menos quatro transmissores para posição 2D, em vez de três. Métodos de diferença de tempo e de ida e volta cancelam o mesmo viés por construção.

| Receiver bias / Viés do receptor | Naive median / Mediana ingênua | Naive P80 / P80 ingênuo | Bias-estimating median / Mediana com viés estimado | Bias-estimating P80 / P80 com viés estimado |
|---:|---:|---:|---:|---:|
| 0 m (0 ns) | 10.34 m / 10,34 m | 15.89 m / 15,89 m | 10.48 m / 10,48 m | 16.09 m / 16,09 m |
| 30 m (~100 ns) | 13.89 m / 13,89 m | 21.09 m / 21,09 m | 10.48 m / 10,48 m | 16.09 m / 16,09 m |
| 100 m (~334 ns) | 39.23 m / 39,23 m | 55.05 m / 55,05 m | 10.48 m / 10,48 m | 16.09 m / 16,09 m |
| 300 m (~1 µs) | 540.66 m / 540,66 m | 568.98 m / 568,98 m | 10.48 m / 10,48 m | 16.09 m / 16,09 m |

Reading: the phone's own clock does not need to be right — a common bias is absorbed almost for free (a small geometry penalty at zero bias: 10.48 m vs. 10.34 m median), and the identical bias-estimating columns are the expected signature of that absorption. Ignoring the bias is not an option: 100 ns already costs metres, and about 1 µs collapses the naive fix entirely. What no estimator can absorb is a *different* timing error at each transmitter, so inter-station synchronization and calibration remain core requirements; and coverage targets must count four receivable transmitters, not three, wherever one-way timing is used.

Leitura: o relógio do próprio celular não precisa estar certo — um viés comum é absorvido quase de graça (uma pequena penalidade de geometria com viés zero: mediana de 10,48 m contra 10,34 m), e as colunas idênticas com viés estimado são a assinatura esperada dessa absorção. Ignorar o viés não é opção: 100 ns já custam metros, e cerca de 1 µs derruba por completo a posição ingênua. O que nenhum estimador absorve é erro de tempo *diferente* em cada transmissor, logo sincronização e calibração entre estações continuam requisitos centrais; e metas de cobertura devem contar quatro transmissores recebíveis, não três, onde quer que tempo só de ida seja usado.

## NLOS / multipath sensitivity / Sensibilidade a NLOS / multipercurso

A reflected path is longer than the direct path, so a non-line-of-sight (NLOS) range is biased *long*, never short. This check isolates that effect: urban geometry (500 m grid, 15 m range noise), each measurement independently NLOS with the stated probability and then carrying an extra positive bias of |N(80 m, 27 m)|, 2,000 paired trials at every row. The 80 m figure is an assumed extra path length, not a Brazilian measurement, and independent contamination is optimistic — in an urban canyon or indoors, several paths can be reflected by the same structures at once. "Robust" is least squares refined by asymmetric Huber reweighting that downweights only implausibly long ranges (residual below −30 m, twice the noise sigma); "least squares" is the plain solver.

Um caminho refletido é mais longo que o caminho direto, logo uma distância sem linha de visada (NLOS) tem viés *para mais*, nunca para menos. Esta verificação isola esse efeito: geometria urbana (grade de 500 m, ruído de distância de 15 m), cada medição independentemente NLOS com a probabilidade indicada e então carregando um viés positivo extra de |N(80 m, 27 m)|, 2.000 tentativas pareadas em cada linha. Os 80 m são um comprimento extra de caminho assumido, não uma medição brasileira, e contaminação independente é otimista — num cânion urbano ou em interiores, vários caminhos podem ser refletidos pelas mesmas estruturas ao mesmo tempo. "Robusto" é mínimos quadrados refinado por reponderação de Huber assimétrica que reduz o peso só de distâncias implausivelmente longas (resíduo abaixo de −30 m, o dobro do sigma do ruído); "mínimos quadrados" é o resolvedor comum.

| NLOS share / Parcela NLOS | Transmitters / Transmissores | Least-squares median / Mediana MQ | Least-squares P80 / P80 MQ | Robust median / Mediana robusta | Robust P80 / P80 robusto | Robust P95 / P95 robusto |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 6 | 10.31 m / 10,31 m | 16.27 m / 16,27 m | 10.31 m / 10,31 m | 16.28 m / 16,28 m | 22.06 m / 22,06 m |
| 10% | 6 | 16.75 m / 16,75 m | 32.44 m / 32,44 m | 13.80 m / 13,80 m | 22.59 m / 22,59 m | 37.78 m / 37,78 m |
| 25% | 6 | 28.50 m / 28,50 m | 45.48 m / 45,48 m | 19.93 m / 19,93 m | 37.86 m / 37,86 m | 79.66 m / 79,66 m |
| 50% | 6 | 39.32 m / 39,32 m | 60.23 m / 60,23 m | 40.07 m / 40,07 m | 79.00 m / 79,00 m | 110.90 m / 110,90 m |
| 0% | 10 | 7.97 m / 7,97 m | 12.32 m / 12,32 m | 8.01 m / 8,01 m | 12.37 m / 12,37 m | 16.90 m / 16,90 m |
| 10% | 10 | 14.07 m / 14,07 m | 24.57 m / 24,57 m | 10.23 m / 10,23 m | 16.34 m / 16,34 m | 23.60 m / 23,60 m |
| 25% | 10 | 22.15 m / 22,15 m | 34.67 m / 34,67 m | 14.12 m / 14,12 m | 23.33 m / 23,33 m | 40.11 m / 40,11 m |
| 50% | 10 | 28.42 m / 28,42 m | 44.33 m / 44,33 m | 24.09 m / 24,09 m | 46.18 m / 46,18 m | 77.57 m / 77,57 m |

Reading: even 10% NLOS already pushes plain least squares past the 30 m P80 target (32.44 m at six transmitters); the robust estimator recovers it (22.59 m) and still helps at 25% (median 28.50 m → 19.93 m), but at six transmitters its P80 (37.86 m) and especially P95 (79.66 m, worse than least squares) show the mitigation running out. Redundancy is the stronger lever: at 25% NLOS, ten transmitters with the robust estimator meet the target (P80 23.33 m). At 50% NLOS nothing here meets it — the robust estimator's tail is worse than least squares at six transmitters (P80 79.00 m vs. 60.23 m), because downweighting cannot tell which half is honest. Consequences for the plan: the 5–30 m urban target is conditional on the NLOS share actually measured per stratum (open street, canyon, indoors) and on receivable-transmitter redundancy well above the four-transmitter minimum; the estimator must be robust *and* integrity-aware, widening the uncertainty circle or falling back to other layers when residuals say the fix cannot be trusted, instead of reporting a falsely precise point.

Leitura: mesmo 10% de NLOS já empurra os mínimos quadrados comuns para além da meta de P80 de 30 m (32,44 m com seis transmissores); o estimador robusto a recupera (22,59 m) e ainda ajuda a 25% (mediana de 28,50 m → 19,93 m), mas com seis transmissores seu P80 (37,86 m) e principalmente seu P95 (79,66 m, pior que mínimos quadrados) mostram a mitigação se esgotando. Redundância é a alavanca mais forte: a 25% de NLOS, dez transmissores com o estimador robusto cumprem a meta (P80 de 23,33 m). A 50% de NLOS nada aqui a cumpre — a cauda do estimador robusto é pior que a de mínimos quadrados com seis transmissores (P80 de 79,00 m contra 60,23 m), porque reduzir pesos não distingue qual metade é honesta. Consequências para o plano: a meta urbana de 5–30 m é condicionada à parcela NLOS realmente medida por estrato (rua aberta, cânion, interiores) e a redundância de transmissores recebíveis bem acima do mínimo de quatro; o estimador precisa ser robusto *e* consciente de integridade, alargando o círculo de incerteza ou recorrendo a outras camadas quando os resíduos disserem que a posição não é confiável, em vez de divulgar um ponto falsamente preciso.

## eLoran cost sensitivity / Sensibilidade de custo do eLoran

Foreign unit costs applied to the station-count bounds above — a bound on the conversation, not a Brazilian budget. Station counts are ceilings of the geometric bounds: 12 (1,000 km radius, triple coverage), 25 (800 km, quadruple), 44 (600 km, quadruple, so one station can fail). European reference: a 2020 maritime cost-benefit study assumed £4 million capital and £0.25 million/year per transmitter, plus £1 million and £0.1 million/year per control centre (two assumed here). United States reference: a 2009 assessment put a new transmitter at about US$ 15 million, reusing existing sites. Currencies are kept separate, with no conversion, because scope and date differ; the 20-year total is undiscounted so the arithmetic stays auditable.

Custos unitários estrangeiros aplicados aos limites de estações acima — um limite para a conversa, não um orçamento brasileiro. As contagens são tetos dos limites geométricos: 12 (raio de 1.000 km, cobertura tripla), 25 (800 km, quádrupla), 44 (600 km, quádrupla, para uma estação poder falhar). Referência europeia: um estudo marítimo de custo-benefício de 2020 assumiu £ 4 milhões de capital e £ 0,25 milhão/ano por transmissor, mais £ 1 milhão e £ 0,1 milhão/ano por centro de controle (dois assumidos aqui). Referência dos Estados Unidos: uma avaliação de 2009 estimou um transmissor novo em cerca de US$ 15 milhões, reaproveitando sítios existentes. As moedas ficam separadas, sem conversão, porque escopo e data diferem; o total de 20 anos é sem desconto, para a aritmética ficar auditável.

| Stations / Estações | European 2020 capital / Capital europeu 2020 | European 2020 operations / Operação europeia 2020 | 20-year undiscounted / 20 anos sem desconto | US 2009 transmitter capital / Capital de transmissores EUA 2009 |
|---:|---:|---:|---:|---:|
| 12 | £50m / £ 50 milhões | £3.2m/year / £ 3,2 milhões/ano | £114m / £ 114 milhões | US$180m / US$ 180 milhões |
| 25 | £102m / £ 102 milhões | £6.45m/year / £ 6,45 milhões/ano | £231m / £ 231 milhões | US$375m / US$ 375 milhões |
| 44 | £178m / £ 178 milhões | £11.2m/year / £ 11,2 milhões/ano | £402m / £ 402 milhões | US$660m / US$ 660 milhões |

Reading: under either foreign reference, the transmitter layer sits in the tens-to-hundreds of millions, not the billions — consistent with the £71 million a smaller country allocated in 2025 just to begin its national eLoran programme. What this does not price is Brazil: land, towers, power autonomy, security, propagation calibration, differential stations, receivers, mobile-network integration, taxes and Amazon logistics may be partly or wholly outside those scopes. The honest claim is narrow — "transmitters alone are not a multi-billion item under published references" — and the national study must still price Brazilian inputs, discount properly, and separate capital, operations and transition.

Leitura: em qualquer das referências estrangeiras, a camada de transmissores fica nas dezenas a centenas de milhões, não nos bilhões — coerente com os £ 71 milhões que um país menor alocou em 2025 só para começar seu programa nacional de eLoran. O que isto não precifica é o Brasil: terreno, torres, autonomia de energia, segurança, calibração de propagação, estações diferenciais, receptores, integração com a rede móvel, impostos e logística amazônica podem estar parcial ou totalmente fora daqueles escopos. A afirmação honesta é estreita — "transmissores sozinhos não são item de vários bilhões nas referências publicadas" — e o estudo nacional ainda precisa precificar insumos brasileiros, descontar corretamente e separar capital, operação e transição.

## Geometry dilution / Diluição geométrica

Transmitter count is not coverage. This check isolates geometry: transmitters spread evenly over an angular sector (360 degrees = evenly all around), linearised GDOP at the urban scenario's 15 m range noise, so RMS error = GDOP × 15 m. Distances do not enter linearised GDOP; only directions do. "Round trip" is true ranges; "pseudorange" is one-way timing that must also estimate the receiver clock bias. No multipath is included, so real canyon errors are worse than this table.

Contagem de transmissores não é cobertura. Esta verificação isola a geometria: transmissores espalhados uniformemente num setor angular (360 graus = uniformemente ao redor), GDOP linearizado com o ruído de distância de 15 m do cenário urbano, logo erro RMS = GDOP × 15 m. Distâncias não entram no GDOP linearizado; só direções. "Ida e volta" são distâncias verdadeiras; "pseudodistância" é tempo só de ida, que também precisa estimar o viés do relógio do receptor. Nenhum multipercurso está incluído, logo erros reais em cânion são piores que esta tabela.

| Transmitters / Transmissores | Angular spread / Abertura angular | Round-trip RMS / RMS ida e volta | Pseudorange RMS / RMS pseudodistância |
|---:|---:|---:|---:|
| 6 | 360° | 12.25 m / 12,25 m | 12.25 m / 12,25 m |
| 6 | 180° | 12.42 m / 12,42 m | 17.56 m / 17,56 m |
| 6 | 120° | 12.62 m / 12,62 m | 32.49 m / 32,49 m |
| 6 | 90° | 14.27 m / 14,27 m | 54.06 m / 54,06 m |
| 6 | 60° | 18.93 m / 18,93 m | 116.12 m / 116,12 m |
| 6 | 30° | 35.11 m / 35,11 m | 451.84 m / 451,84 m |
| 10 | 360° | 9.49 m / 9,49 m | 9.49 m / 9,49 m |
| 10 | 180° | 9.53 m / 9,53 m | 14.70 m / 14,70 m |
| 10 | 120° | 10.00 m / 10,00 m | 27.68 m / 27,68 m |
| 10 | 90° | 11.52 m / 11,52 m | 46.30 m / 46,30 m |
| 10 | 60° | 15.50 m / 15,50 m | 99.78 m / 99,78 m |
| 10 | 30° | 29.02 m / 29,02 m | 389.03 m / 389,03 m |

Reading: all around, estimating the clock bias is free by symmetry (12.25 m either way with six transmitters), which is why the earlier clock-bias table looked benign — its grid geometry was favourable. In a narrow sector the unknown bias is nearly indistinguishable from moving along the sector, so one-way pseudoranges collapse (54.06 m RMS at 90 degrees, 116.12 m at 60) while round-trip ranges degrade gently (14.27 m and 18.93 m). More transmitters inside the same sector do not rescue one-way timing: ten at 60 degrees still give 99.78 m. Consequences for the plan: coverage targets and pilot strata must be specified by angular spread/GDOP, not transmitter count alone; where transmitters are one-sided (urban canyon, highway corridor, coastline), one-way timing cannot be the only method — round trip, time difference, a disciplined receiver clock, or another layer is required; and the uncertainty shown to the user must be an ellipse elongated along the weak direction, not a circle. The same arithmetic applies to any one-way layer, including eLoran receivers with undisciplined clocks near a one-sided station geometry.

Leitura: ao redor, estimar o viés do relógio é grátis por simetria (12,25 m dos dois jeitos com seis transmissores), e é por isso que a tabela anterior de viés de relógio parecia benigna — sua geometria em grade era favorável. Num setor estreito, o viés desconhecido é quase indistinguível de deslocamento ao longo do setor, logo pseudodistâncias só de ida desabam (RMS de 54,06 m a 90 graus, 116,12 m a 60) enquanto distâncias de ida e volta degradam suavemente (14,27 m e 18,93 m). Mais transmissores dentro do mesmo setor não salvam o tempo só de ida: dez a 60 graus ainda dão 99,78 m. Consequências para o plano: metas de cobertura e estratos do piloto devem ser especificados por abertura angular/GDOP, não só por contagem de transmissores; onde os transmissores forem unilaterais (cânion urbano, corredor rodoviário, litoral), tempo só de ida não pode ser o único método — é preciso ida e volta, diferença de tempo, relógio do receptor disciplinado ou outra camada; e a incerteza mostrada ao usuário deve ser elipse alongada na direção fraca, não círculo. A mesma aritmética vale para qualquer camada só de ida, inclusive receptores eLoran com relógio não disciplinado perto de geometria de estações unilateral.

## Service availability / Disponibilidade do serviço

Coverage at exactly the minimum transmitter count is fragile. This check is exact binomial arithmetic: a fix needs at least four transmitters up (one-way pseudoranges with an unknown receiver clock bias), each transmitter in range is independently available with the stated probability, and downtime is the unavailable share of an 8,760-hour year. The 95% and 99% per-transmitter figures are assumptions for sensitivity, not measured Brazilian availability — the pilot and operator contracts must measure and publish the real ones, counting planned maintenance as unavailability. The last two columns add a 1% common-cause outage (shared power, backhaul, a regional event, a maintenance error) that takes every counted transmitter down together.

Cobertura exatamente no mínimo de transmissores é frágil. Esta verificação é aritmética binomial exata: a posição exige pelo menos quatro transmissores no ar (pseudodistâncias só de ida com viés de relógio do receptor desconhecido), cada transmissor ao alcance está independentemente disponível com a probabilidade indicada, e a indisponibilidade é a parcela fora do ar de um ano de 8.760 horas. Os 95% e 99% por transmissor são premissas para sensibilidade, não disponibilidade brasileira medida — o piloto e os contratos com operadoras devem medir e publicar as reais, contando manutenção programada como indisponibilidade. As duas últimas colunas somam uma causa comum de 1% (energia, backhaul, evento regional ou erro de manutenção compartilhado) que derruba juntos todos os transmissores contados.

| Per transmitter / Por transmissor | In range / Ao alcance | Service / Serviço | Downtime / Fora do ar | With 1% common cause / Com causa comum de 1% | Downtime / Fora do ar |
|---:|---:|---:|---:|---:|---:|
| 95% | 4 | 81.4506% / 81,4506% | 1,624.93 h/year / 1.624,93 h/ano | 80.6361% / 80,6361% | 1,696.28 h/year / 1.696,28 h/ano |
| 95% | 5 | 97.7407% / 97,7407% | 197.91 h/year / 197,91 h/ano | 96.7633% / 96,7633% | 283.53 h/year / 283,53 h/ano |
| 95% | 6 | 99.7770% / 99,7770% | 19.53 h/year / 19,53 h/ano | 98.7792% / 98,7792% | 106.94 h/year / 106,94 h/ano |
| 95% | 8 | 99.9985% / 99,9985% | 0.13 h/year / 0,13 h/ano | 98.9985% / 98,9985% | 87.73 h/year / 87,73 h/ano |
| 99% | 4 | 96.0596% / 96,0596% | 345.18 h/year / 345,18 h/ano | 95.0990% / 95,0990% | 429.33 h/year / 429,33 h/ano |
| 99% | 5 | 99.9020% / 99,9020% | 8.59 h/year / 8,59 h/ano | 98.9030% / 98,9030% | 96.10 h/year / 96,10 h/ano |
| 99% | 6 | 99.9980% / 99,9980% | 0.17 h/year / 0,17 h/ano | 98.9981% / 98,9981% | 87.77 h/year / 87,77 h/ano |
| 99% | 8 | >99.9999% / >99,9999% | <0.01 h/year / <0,01 h/ano | 99.0000% / 99,0000% | 87.60 h/year / 87,60 h/ano |

Reading: at 99% per transmitter, the bare minimum of four in range is a 96.06% service — about 345 hours a year with no fix — while one spare transmitter cuts downtime to 8.59 hours and two spares to 0.17 hours. At 95% per transmitter the minimum is unusable as a service (81.45%, about 1,625 hours a year) and even six in range leave 19.53 hours. But redundancy only fixes independent failures: a 1% common cause caps every configuration at 99% (about 88 hours a year), so eight transmitters sharing power or backhaul are worth less than six diverse ones. Consequences for the plan: coverage must be specified and published as an availability target per area and stratum, with at least one or two spare transmitters above the minimum, staggered maintenance, and diverse power, backhaul and operators; and the same arithmetic turns eLoran triple/quadruple coverage from a slogan ("one station can fail") into hours per year that a national study must state and a contract must enforce.

Leitura: a 99% por transmissor, o mínimo exato de quatro ao alcance é um serviço de 96,06% — cerca de 345 horas por ano sem posição —, enquanto um transmissor de reserva corta a indisponibilidade para 8,59 horas e dois de reserva, para 0,17 hora. A 95% por transmissor, o mínimo é inutilizável como serviço (81,45%, cerca de 1.625 horas por ano) e mesmo seis ao alcance deixam 19,53 horas. Mas redundância só corrige falhas independentes: uma causa comum de 1% impõe teto de 99% a qualquer configuração (cerca de 88 horas por ano), logo oito transmissores compartilhando energia ou backhaul valem menos que seis diversos. Consequências para o plano: cobertura deve ser especificada e publicada como meta de disponibilidade por área e estrato, com pelo menos um ou dois transmissores de reserva acima do mínimo, manutenção escalonada e diversidade de energia, backhaul e operadoras; e a mesma aritmética transforma a cobertura tripla/quádrupla do eLoran de slogan ("uma estação pode falhar") em horas por ano que o estudo nacional deve declarar e o contrato deve exigir.

## Integrity detection / Detecção de integridade

Can residual monitoring catch one biased or spoofed measurement? This check linearises pseudoranges from transmitters evenly all around the user (favourable geometry), estimating x, y and the receiver clock bias — three unknowns, so n transmitters leave n−3 residual degrees of freedom. One measurement carries an extra bias (a spoofed, miscalibrated or badly reflected signal); the rest carry only Gaussian noise at the urban scenario's 15 m sigma. Detection is the standard residual chi-square test calibrated to a 0.1% false-alarm rate (simulated false alarms: 0.05–0.07%), over 4,000 seeded trials per row. Bias sizes are assumed for sensitivity, not measured attack data, and narrow-sector geometry would be worse.

O monitoramento de resíduos consegue pegar uma medição enviesada ou falsificada? Esta verificação lineariza pseudodistâncias de transmissores uniformemente ao redor do usuário (geometria favorável), estimando x, y e o viés do relógio do receptor — três incógnitas, logo n transmissores deixam n−3 graus de liberdade nos resíduos. Uma medição carrega um viés extra (sinal falsificado, descalibrado ou mal refletido); as demais carregam só ruído gaussiano com o sigma urbano de 15 m. A detecção é o teste qui-quadrado padrão dos resíduos, calibrado para 0,1% de alarme falso (alarmes falsos simulados: 0,05–0,07%), em 4.000 tentativas com semente fixa por linha. Os tamanhos de viés são premissas para sensibilidade, não dados medidos de ataque, e geometria de setor estreito seria pior.

| Transmitters / Transmissores | Bias in one measurement / Viés numa medição | Detected / Detectado | Median position error / Erro mediano de posição |
|---:|---:|---:|---:|
| 4 | 60 m | 9.83% / 9,83% | 31.95 m / 31,95 m |
| 4 | 100 m | 51.78% / 51,78% | 51.18 m / 51,18 m |
| 4 | 150 m | 95.33% / 95,33% | 75.76 m / 75,76 m |
| 5 | 60 m | 15.00% / 15,00% | 25.74 m / 25,74 m |
| 5 | 100 m | 72.75% / 72,75% | 41.06 m / 41,06 m |
| 5 | 150 m | 99.62% / 99,62% | 60.70 m / 60,70 m |
| 6 | 60 m | 17.55% / 17,55% | 21.85 m / 21,85 m |
| 6 | 100 m | 81.42% / 81,42% | 34.42 m / 34,42 m |
| 6 | 150 m | 99.92% / 99,92% | 50.64 m / 50,64 m |
| 8 | 60 m | 19.78% / 19,78% | 16.83 m / 16,83 m |
| 8 | 100 m | 88.25% / 88,25% | 26.13 m / 26,13 m |
| 8 | 150 m | 100.00% / 100,00% | 38.20 m / 38,20 m |

Reading: residual monitoring alone is weak exactly where it matters. A 60 m bias — four times the noise sigma, enough to pull the median position to 31.95 m at the four-transmitter minimum, past the 30 m urban target — is detected only 9.83% of the time there and still only 19.78% with eight transmitters, because the alarm threshold must stay above ordinary noise. A 100 m bias escapes about half the time at the minimum (51.78% detected). Four transmitters can raise an alarm but cannot identify the culprit: excluding one leaves an untestable remainder, so exclusion with retest needs at least five, and six or more to keep redundancy afterwards. And a coordinated spoof that shifts every measurement consistently produces no residual at any count. Consequences for the plan: coverage must be specified with an integrity level (detect, exclude, retest), not only availability; signal/assistance authentication, cross-layer comparison (GNSS, terrestrial layers, sensors, map) and impossible-jump checks are requirements, not extras; and where integrity cannot be established, the application must widen uncertainty or declare no trustworthy position instead of showing a confident wrong point.

Leitura: o monitoramento de resíduos sozinho é fraco exatamente onde importa. Um viés de 60 m — quatro vezes o sigma do ruído, suficiente para levar a posição mediana a 31,95 m no mínimo de quatro transmissores, além da meta urbana de 30 m — é detectado só 9,83% das vezes ali e ainda só 19,78% com oito transmissores, porque o limiar de alarme precisa ficar acima do ruído comum. Um viés de 100 m escapa cerca de metade das vezes no mínimo (51,78% detectado). Quatro transmissores podem soar o alarme, mas não identificar o culpado: excluir um deixa um resto não testável, logo excluir e retestar exige pelo menos cinco, e seis ou mais para manter redundância depois. E um spoofing coordenado que desloca todas as medições de forma consistente não produz resíduo em nenhuma contagem. Consequências para o plano: cobertura deve ser especificada com nível de integridade (detectar, excluir, retestar), não só disponibilidade; autenticação de sinal/dados de assistência, comparação entre camadas (GNSS, camadas terrestres, sensores, mapa) e checagem de saltos impossíveis são requisitos, não extras; e onde a integridade não puder ser estabelecida, o aplicativo deve alargar a incerteza ou declarar que não há posição confiável, em vez de mostrar um ponto errado com confiança.

## Dead reckoning between fixes / Navegação estimada entre correções

Sensors (accelerometer, gyroscope, compass, step counting) carry the position between terrestrial fixes, but how far? This check is exact straight-line arithmetic: travelling a true distance while the estimated heading is off by a constant angle and the estimated speed or step length is off by a constant scale factor puts the estimated position a fixed share of the distance travelled away from the truth, so error grows in proportion to distance however good the last fix was. The table reports that growth per kilometre, the distance at which it consumes the 30 m urban budget on its own, and the time that takes at walking (1.4 m/s), urban driving (10 m/s) and highway (30 m/s) speeds. Heading and scale errors are assumptions for sensitivity — the 10-degree row is a compass disturbed by steel and concrete — not measured phone data; turns, map matching and zero-velocity updates can do better, and a gyro bias that itself drifts can do worse.

Sensores (acelerômetro, giroscópio, bússola, contagem de passos) carregam a posição entre correções terrestres, mas até onde? Esta verificação é aritmética exata em linha reta: percorrer uma distância verdadeira com o rumo estimado desviado por um ângulo constante e a velocidade ou o passo estimado desviado por um fator de escala constante coloca a posição estimada a uma parcela fixa da distância percorrida da verdade, logo o erro cresce em proporção à distância, por melhor que tenha sido a última correção. A tabela mostra esse crescimento por quilômetro, a distância em que ele consome sozinho o orçamento urbano de 30 m e o tempo que isso leva a pé (1,4 m/s), dirigindo na cidade (10 m/s) e em rodovia (30 m/s). Erros de rumo e de escala são premissas para sensibilidade — a linha de 10 graus é uma bússola perturbada por aço e concreto —, não dados medidos de celular; curvas, correspondência com mapa e atualizações de velocidade zero podem fazer melhor, e um viés de giroscópio que ele mesmo deriva pode fazer pior.

| Heading error / Erro de rumo | Scale error / Erro de escala | Growth / Crescimento | Distance to 30 m / Distância até 30 m | At 1.4 m/s / A 1,4 m/s | At 10 m/s / A 10 m/s | At 30 m/s / A 30 m/s |
|---:|---:|---:|---:|---:|---:|---:|
| 1° | 0% | 17.45 m/km / 17,45 m/km | 1,718.9 m / 1.718,9 m | 1,227.8 s / 1.227,8 s | 171.9 s / 171,9 s | 57.3 s / 57,3 s |
| 1° | 2% | 26.66 m/km / 26,66 m/km | 1,125.3 m / 1.125,3 m | 803.8 s / 803,8 s | 112.5 s / 112,5 s | 37.5 s / 37,5 s |
| 1° | 5% | 53.10 m/km / 53,10 m/km | 564.9 m / 564,9 m | 403.5 s / 403,5 s | 56.5 s / 56,5 s | 18.8 s / 18,8 s |
| 3° | 0% | 52.35 m/km / 52,35 m/km | 573.0 m / 573,0 m | 409.3 s / 409,3 s | 57.3 s / 57,3 s | 19.1 s / 19,1 s |
| 3° | 2% | 56.53 m/km / 56,53 m/km | 530.7 m / 530,7 m | 379.1 s / 379,1 s | 53.1 s / 53,1 s | 17.7 s / 17,7 s |
| 3° | 5% | 73.33 m/km / 73,33 m/km | 409.1 m / 409,1 m | 292.2 s / 292,2 s | 40.9 s / 40,9 s | 13.6 s / 13,6 s |
| 10° | 0% | 174.31 m/km / 174,31 m/km | 172.1 m / 172,1 m | 122.9 s / 122,9 s | 17.2 s / 17,2 s | 5.7 s / 5,7 s |
| 10° | 2% | 177.18 m/km / 177,18 m/km | 169.3 m / 169,3 m | 120.9 s / 120,9 s | 16.9 s / 16,9 s | 5.6 s / 5,6 s |
| 10° | 5% | 185.48 m/km / 185,48 m/km | 161.7 m / 161,7 m | 115.5 s / 115,5 s | 16.2 s / 16,2 s | 5.4 s / 5,4 s |

Reading: dead reckoning is a bridge, not a layer. Even with a good 1-degree heading and 2% scale error, drift alone consumes the 30 m budget after about 1,125 m — under 40 seconds at highway speed, under two minutes driving in a city, about 13 minutes on foot. At 3 degrees the budget lasts about 531 m, and a disturbed 10-degree compass consumes it in about 162 m, roughly two minutes on foot. Consequences for the plan: the correction interval (maximum time and distance between trustworthy fixes) is a service parameter to specify per stratum and speed class, not an implementation detail; displayed uncertainty must grow with time and distance since the last fix and show the fix's age; and coverage gaps longer than a few hundred metres cannot be papered over with sensors alone — they need another layer, map constraints proven in the pilot, or an honest declaration of degraded position.

Leitura: navegação estimada é ponte, não camada. Mesmo com rumo bom de 1 grau e erro de escala de 2%, a deriva sozinha consome o orçamento de 30 m após cerca de 1.125 m — menos de 40 segundos em velocidade de rodovia, menos de dois minutos dirigindo na cidade, cerca de 13 minutos a pé. A 3 graus, o orçamento dura cerca de 531 m, e uma bússola perturbada de 10 graus o consome em cerca de 162 m, aproximadamente dois minutos a pé. Consequências para o plano: o intervalo de correção (tempo e distância máximos entre correções confiáveis) é parâmetro de serviço a especificar por estrato e classe de velocidade, não detalhe de implementação; a incerteza mostrada deve crescer com tempo e distância desde a última correção e mostrar a idade dela; e lacunas de cobertura maiores que algumas centenas de metros não se tapam só com sensores — precisam de outra camada, de restrições de mapa comprovadas no piloto ou de declaração honesta de posição degradada.

## Transmitter coordinate errors / Erros de coordenada dos transmissores

The coordinates in the assistance data are part of the measurement. This check keeps the urban geometry (500 m grid, 15 m range noise, no multipath) and corrupts only the assumed transmitter coordinates, reusing the same 2,000 seeded trials in every row. "Independent" means each coordinate is off by a Gaussian error of the stated sigma per axis (a sloppy survey, a rooftop antenna recorded at the building centroid). "Common shift" means every coordinate is displaced by the same vector (a datum/frame mismatch between the assistance database and the map). Sigmas and shifts are assumptions for sensitivity, not a survey of any real antenna database.

As coordenadas nos dados de assistência fazem parte da medição. Esta verificação mantém a geometria urbana (grade de 500 m, ruído de distância de 15 m, sem multipercurso) e corrompe só as coordenadas assumidas dos transmissores, reusando as mesmas 2.000 tentativas com semente fixa em cada linha. "Independente" significa cada coordenada desviada por um erro gaussiano do sigma indicado por eixo (levantamento malfeito, antena de telhado registrada no centro do prédio). "Deslocamento comum" significa todas as coordenadas deslocadas pelo mesmo vetor (incompatibilidade de datum/referencial entre a base de assistência e o mapa). Sigmas e deslocamentos são premissas para sensibilidade, não um levantamento de nenhuma base real de antenas.

| Error mode / Modo de erro | Coordinate error / Erro de coordenada | Transmitters / Transmissores | Median / Mediana | P80 | P95 |
|---|---:|---:|---:|---:|---:|
| Independent sigma / Sigma independente | 0 m | 6 | 10.44 m / 10,44 m | 16.27 m / 16,27 m | 22.37 m / 22,37 m |
| Independent sigma / Sigma independente | 3 m | 6 | 10.76 m / 10,76 m | 16.42 m / 16,42 m | 22.68 m / 22,68 m |
| Independent sigma / Sigma independente | 10 m | 6 | 12.66 m / 12,66 m | 19.27 m / 19,27 m | 26.18 m / 26,18 m |
| Independent sigma / Sigma independente | 30 m | 6 | 23.39 m / 23,39 m | 35.53 m / 35,53 m | 49.08 m / 49,08 m |
| Independent sigma / Sigma independente | 30 m | 10 | 17.89 m / 17,89 m | 27.58 m / 27,58 m | 37.42 m / 37,42 m |
| Common shift / Deslocamento comum | 10 m | 6 | 13.86 m / 13,86 m | 20.66 m / 20,66 m | 27.22 m / 27,22 m |
| Common shift / Deslocamento comum | 10 m | 10 | 12.56 m / 12,56 m | 17.62 m / 17,62 m | 22.72 m / 22,72 m |
| Common shift / Deslocamento comum | 30 m | 6 | 31.36 m / 31,36 m | 38.64 m / 38,64 m | 45.55 m / 45,55 m |
| Common shift / Deslocamento comum | 30 m | 10 | 30.91 m / 30,91 m | 36.51 m / 36,51 m | 41.85 m / 41,85 m |

Reading: independent coordinate errors behave like extra range noise, so redundancy dilutes them — at 30 m sigma, P80 is 35.53 m with six transmitters but 27.58 m with ten, and a survey accurate to a few metres (3 m sigma) is negligible next to the 15 m range noise. A common shift is the dangerous shape: the solver returns a position displaced by exactly the shift, residuals unchanged, so residual integrity monitoring cannot see it and no transmitter count dilutes it — a 30 m frame mismatch puts the median at 31.36 m with six transmitters and 30.91 m with ten, spending the whole urban budget before any radio effect. Consequences for the plan: assistance data must carry a stated coordinate-accuracy tolerance (a few metres), an explicit reference frame and epoch, a version and expiry, and re-survey after any antenna move; and because only an outside reference can catch a common shift, known reference receivers (ground control) must continuously check that their computed position matches their surveyed position, with an alarm on systematic offset.

Leitura: erros independentes de coordenada se comportam como ruído de distância extra, logo a redundância os dilui — com sigma de 30 m, o P80 é de 35,53 m com seis transmissores, mas de 27,58 m com dez, e um levantamento preciso a poucos metros (sigma de 3 m) é desprezível diante do ruído de distância de 15 m. O deslocamento comum é a forma perigosa: o estimador devolve uma posição deslocada exatamente pelo deslocamento, com resíduos inalterados, logo o monitoramento de integridade por resíduos não o enxerga e nenhuma contagem de transmissores o dilui — uma incompatibilidade de referencial de 30 m coloca a mediana em 31,36 m com seis transmissores e 30,91 m com dez, gastando todo o orçamento urbano antes de qualquer efeito de rádio. Consequências para o plano: os dados de assistência devem trazer tolerância declarada de precisão de coordenada (poucos metros), referencial e época explícitos, versão e validade, e novo levantamento após qualquer mudança de antena; e, como só uma referência externa pega um deslocamento comum, receptores de referência conhecidos (controle de solo) devem verificar continuamente se sua posição calculada bate com a posição levantada, com alarme para desvio sistemático.

## eLoran propagation delay (ASF) / Atraso de propagação do eLoran (ASF)

A groundwave over land does not travel at the free-space speed: the extra delay — the additional secondary factor (ASF) — depends on ground conductivity along each path and varies with season, temperature and humidity. Published Loran/eLoran work puts the uncorrected ASF itself at roughly 1–8 microseconds over a continental landmass, varying by 1–2 microseconds even in a local area, with diurnal temporal variation under 100 ns and larger, slowly varying seasonal variation; at 10 ns ≈ 3 m of range, a 20 m class target needs total variation under roughly 65 ns (sources in `docs/SOURCES.md`). This check uses regional geometry — stations evenly around the user at 500 km, user within 100 km of the centre, 10 m receiver range noise, pseudoranges solved with the receiver clock bias estimated, the same 2,000 seeded trials in every row. "Independent residual" is the per-station ASF error left after maps and differential corrections (Gaussian, stated sigma). "Common offset" is every station wrong by the same fixed amount, as with a stale seasonal map. Sigmas and offsets are assumptions for sensitivity anchored to the published magnitudes, not measurements over Brazilian soil.

Uma onda de solo sobre terra não viaja à velocidade do espaço livre: o atraso extra — o fator secundário adicional (ASF) — depende da condutividade do solo ao longo de cada trajeto e varia com estação do ano, temperatura e umidade. Trabalhos publicados sobre Loran/eLoran colocam o próprio ASF sem correção em cerca de 1–8 microssegundos sobre uma massa de terra continental, variando de 1–2 microssegundos mesmo numa área local, com variação temporal diurna abaixo de 100 ns e variação sazonal maior e lenta; a 10 ns ≈ 3 m de distância, uma meta da classe de 20 m exige variação total abaixo de cerca de 65 ns (fontes em `docs/SOURCES.md`). Esta verificação usa geometria regional — estações uniformemente ao redor do usuário a 500 km, usuário a até 100 km do centro, ruído de distância do receptor de 10 m, pseudodistâncias resolvidas estimando o viés do relógio do receptor, as mesmas 2.000 tentativas com semente fixa em cada linha. "Resíduo independente" é o erro de ASF por estação que resta após mapas e correções diferenciais (gaussiano, sigma indicado). "Deslocamento comum" é todas as estações erradas pelo mesmo valor fixo, como num mapa sazonal desatualizado. Sigmas e deslocamentos são premissas para sensibilidade ancoradas nas magnitudes publicadas, não medições sobre solo brasileiro.

| Error mode / Modo de erro | ASF error / Erro de ASF | Stations / Estações | Median position / Posição mediana | P80 position / Posição P80 | Median timing error / Erro mediano de tempo |
|---|---:|---:|---:|---:|---:|
| Independent residual sigma / Sigma de resíduo independente | 0 ns | 4 | 8.28 m / 8,28 m | 12.56 m / 12,56 m | 11.4 ns / 11,4 ns |
| Independent residual sigma / Sigma de resíduo independente | 30 ns | 4 | 11.14 m / 11,14 m | 16.68 m / 16,68 m | 15.1 ns / 15,1 ns |
| Independent residual sigma / Sigma de resíduo independente | 65 ns | 4 | 18.13 m / 18,13 m | 27.19 m / 27,19 m | 24.7 ns / 24,7 ns |
| Independent residual sigma / Sigma de resíduo independente | 100 ns | 4 | 26.30 m / 26,30 m | 39.13 m / 39,13 m | 36.1 ns / 36,1 ns |
| Independent residual sigma / Sigma de resíduo independente | 100 ns | 5 | 23.18 m / 23,18 m | 35.68 m / 35,68 m | 31.4 ns / 31,4 ns |
| Independent residual sigma / Sigma de resíduo independente | 300 ns | 4 | 75.39 m / 75,39 m | 114.76 m / 114,76 m | 104.0 ns / 104,0 ns |
| Common offset / Deslocamento comum | 100 ns | 4 | 8.28 m / 8,28 m | 12.56 m / 12,56 m | 100.6 ns / 100,6 ns |
| Common offset / Deslocamento comum | 1,000 ns / 1.000 ns | 4 | 8.28 m / 8,28 m | 12.56 m / 12,56 m | 1,000.6 ns / 1.000,6 ns |

Reading: the accuracy target is an ASF-residual budget in disguise. With no residual ASF error the regional fix is at P80 12.56 m, inside the 10–20 m target; a 65 ns residual sigma — the whole variation budget the published 20 m class arithmetic allows — already puts P80 at 27.19 m, and 100 ns at 39.13 m, past the tens-of-metres target before any other error source; a fifth station only softens 100 ns to 35.68 m. And the common shape is the timing trap: a 1 microsecond ASF offset shared by every station leaves position exactly unchanged, because the clock estimate absorbs it, while the timing output is wrong by the full microsecond behind a perfectly good-looking fix. Consequences for the plan: ASF must be surveyed per path and published as signed, versioned, season-aware correction grids; differential reference stations must refresh the time-varying part; the pilot must re-measure ASF across seasons and biomes before any 10–20 m claim; and timing users need their own ASF integrity check, because position residuals cannot see a common offset.

Leitura: a meta de precisão é, disfarçado, um orçamento de resíduo de ASF. Sem erro residual de ASF, a posição regional fica em P80 de 12,56 m, dentro da meta de 10–20 m; um sigma residual de 65 ns — todo o orçamento de variação que a aritmética publicada da classe de 20 m permite — já coloca o P80 em 27,19 m, e 100 ns em 39,13 m, além da meta de dezenas de metros antes de qualquer outra fonte de erro; uma quinta estação só suaviza 100 ns para 35,68 m. E a forma comum é a armadilha do tempo: um deslocamento de ASF de 1 microssegundo compartilhado por todas as estações deixa a posição exatamente inalterada, porque a estimativa do relógio o absorve, enquanto a saída de tempo erra pelo microssegundo inteiro atrás de uma posição com aparência perfeita. Consequências para o plano: o ASF deve ser levantado por trajeto e publicado como grades de correção assinadas, versionadas e cientes da estação do ano; estações diferenciais de referência devem atualizar a parte que varia no tempo; o piloto deve remediar o ASF entre estações do ano e biomas antes de qualquer afirmação de 10–20 m; e usuários de tempo precisam de verificação de integridade de ASF própria, porque resíduos de posição não enxergam deslocamento comum.

## Vertical observability / Observabilidade vertical

Terrestrial transmitters sit near one plane, so the vertical component of every line-of-sight direction is tiny and nearly equal — the ranges barely see height. This check is linearised covariance arithmetic at the true position: transmitters evenly around the user at a fixed radius, equal range noise, unknowns x, y, z and, for one-way pseudoranges, the receiver clock bias. A "height prior" is one extra pseudo-measurement of height with the stated sigma, standing for a barometer, terrain model or floor database. Radii, heights and sigmas are assumptions for sensitivity, not a survey of any real network.

Transmissores terrestres ficam quase num mesmo plano, logo a componente vertical de cada direção de visada é minúscula e quase igual — as distâncias quase não enxergam altura. Esta verificação é aritmética de covariância linearizada na posição verdadeira: transmissores uniformemente ao redor do usuário a raio fixo, ruído de distância igual, incógnitas x, y, z e, para pseudodistâncias só de ida, o viés do relógio do receptor. Um "prior de altura" é uma pseudomedição extra de altura com o sigma indicado, representando barômetro, modelo de terreno ou base de andares. Raios, alturas e sigmas são premissas para sensibilidade, não um levantamento de nenhuma rede real.

| Scenario / Cenário | Measurement / Medição | Transmitters / Transmissores | Range noise / Ruído de distância | Height prior / Prior de altura | Horizontal RMS / RMS horizontal | Vertical sigma / Sigma vertical |
|---|---|---:|---:|---:|---:|---:|
| Urban, equal 30 m towers at 500 m / Urbano, torres iguais de 30 m a 500 m | Pseudorange / Pseudodistância | 6 | 15 m | — | — | Not identifiable / Não identificável |
| Urban, equal 30 m towers at 500 m / Urbano, torres iguais de 30 m a 500 m | Round trip / Ida e volta | 6 | 15 m | — | 12.27 m / 12,27 m | 107.61 m / 107,61 m |
| Urban, varied towers 10–60 m at 500 m / Urbano, torres variadas de 10–60 m a 500 m | Pseudorange / Pseudodistância | 6 | 15 m | — | 24.98 m / 24,98 m | 504.67 m / 504,67 m |
| Urban, varied towers 10–60 m at 500 m / Urbano, torres variadas de 10–60 m a 500 m | Round trip / Ida e volta | 6 | 15 m | — | 13.00 m / 13,00 m | 99.75 m / 99,75 m |
| Urban, equal towers / Urbano, torres iguais | Pseudorange / Pseudodistância | 6 | 15 m | 5 m | 12.27 m / 12,27 m | 5.00 m / 5,00 m |
| eLoran, 200 m masts at 500 km / eLoran, mastros de 200 m a 500 km | Pseudorange / Pseudodistância | 4 | 10 m | — | — | Not identifiable / Não identificável |
| eLoran, 200 m masts at 500 km / eLoran, mastros de 200 m a 500 km | Round trip / Ida e volta | 4 | 10 m | — | 10.00 m / 10,00 m | 12,500.00 m / 12.500,00 m |
| eLoran, 200 m masts at 500 km / eLoran, mastros de 200 m a 500 km | Pseudorange / Pseudodistância | 4 | 10 m | 5 m | 10.00 m / 10,00 m | 5.00 m / 5,00 m |
| Indoor anchors 1–4 m at 20 m / Âncoras internas de 1–4 m a 20 m | Round trip / Ida e volta | 6 | 0.3 m / 0,3 m | — | 0.26 m / 0,26 m | 1.84 m / 1,84 m |

Reading: with equal-height transmitters the vertical line-of-sight component is identical in every measurement, hence exactly collinear with the clock-bias column — height and clock cannot be separated from pseudoranges at all, however good the horizontal geometry. Removing the clock column (round trip) still leaves a vertical sigma about nine times the horizontal RMS in the urban geometry and 12.5 km for eLoran. Varied tower heights break the exact collinearity but leave a 504.67 m vertical sigma, and freely estimating that height degrades the horizontal RMS from about 12 m to 24.98 m — an unconstrained third dimension taxes the two dimensions that work. A 5 m height prior restores the horizontal RMS and the vertical sigma becomes the prior itself: the ranges contribute almost nothing to height. Only short-range anchors with real height diversity reach a metre-class vertical sigma (1.84 m), still several times their horizontal RMS. Consequences for the plan: the terrestrial service is specified and displayed as 2-D position plus time; height comes from a named source — barometer calibrated at known points, terrain model, floor database — with its own declared uncertainty and pilot metric (for example floor identification); and uses that need trustworthy height, such as aviation, keep their own height sources instead of inheriting a terrestrial 3-D promise the geometry cannot keep.

Leitura: com transmissores de mesma altura, a componente vertical da visada é idêntica em cada medição, logo exatamente colinear com a coluna do viés de relógio — altura e relógio não podem ser separados das pseudodistâncias de forma alguma, por melhor que seja a geometria horizontal. Remover a coluna do relógio (ida e volta) ainda deixa um sigma vertical cerca de nove vezes o RMS horizontal na geometria urbana e de 12,5 km no eLoran. Alturas variadas de torre quebram a colinearidade exata, mas deixam sigma vertical de 504,67 m, e estimar essa altura livre degrada o RMS horizontal de cerca de 12 m para 24,98 m — uma terceira dimensão sem restrição cobra pedágio das duas dimensões que funcionam. Um prior de altura de 5 m restaura o RMS horizontal e o sigma vertical vira o próprio prior: as distâncias contribuem quase nada para a altura. Só âncoras de curto alcance com diversidade real de altura chegam a sigma vertical da classe de metros (1,84 m), ainda várias vezes o RMS horizontal delas. Consequências para o plano: o serviço terrestre é especificado e exibido como posição 2D mais tempo; a altura vem de fonte nomeada — barômetro calibrado em pontos conhecidos, modelo de terreno, base de andares — com incerteza própria declarada e métrica de piloto própria (por exemplo, identificação de andar); e usos que precisam de altura confiável, como aviação, mantêm suas fontes próprias de altura em vez de herdar uma promessa terrestre 3D que a geometria não sustenta.

## Velocity and heading from position fixes / Velocidade e rumo a partir de posições

Position accuracy does not imply velocity accuracy. Differencing two fixes divides their noise by the interval; a least-squares slope over a window averages noise down but describes the window centre, not the present, and smooths over acceleration inside the window. This check is exact error-propagation arithmetic: per-axis fix sigma of 10 m (assumed for sensitivity, not a measurement of any real network), independent fix errors except in the last row, fixes at 1 Hz for the slope rows. Heading sigma is atan(sigma_v / speed), shown at walking speed (1.4 m/s) and vehicle speed (15 m/s).

Precisão de posição não implica precisão de velocidade. Diferenciar duas posições divide o ruído delas pelo intervalo; uma inclinação de mínimos quadrados sobre uma janela reduz o ruído por média, mas descreve o centro da janela, não o presente, e suaviza acelerações dentro da janela. Esta verificação é aritmética exata de propagação de erro: sigma por eixo de 10 m por posição (assumido para sensibilidade, não medição de rede real), erros independentes exceto na última linha, posições a 1 Hz nas linhas de inclinação. O sigma de rumo é atan(sigma_v / velocidade), mostrado a pé (1,4 m/s) e em veículo (15 m/s).

| Method / Método | Window / Janela | Estimate age / Idade da estimativa | Velocity sigma / Sigma de velocidade | Heading sigma, walking / Sigma de rumo, a pé | Heading sigma, vehicle / Sigma de rumo, veículo |
|---|---:|---:|---:|---:|---:|
| Difference / Diferença | 1 s | 0.5 s / 0,5 s | 14.142 m/s (50.91 km/h) / 14,142 m/s (50,91 km/h) | 84.35° / 84,35° | 43.31° / 43,31° |
| Difference / Diferença | 5 s | 2.5 s / 2,5 s | 2.828 m/s (10.18 km/h) / 2,828 m/s (10,18 km/h) | 63.67° / 63,67° | 10.68° / 10,68° |
| Difference / Diferença | 10 s | 5 s / 5 s | 1.414 m/s (5.09 km/h) / 1,414 m/s (5,09 km/h) | 45.29° / 45,29° | 5.39° / 5,39° |
| Difference / Diferença | 30 s | 15 s / 15 s | 0.471 m/s (1.70 km/h) / 0,471 m/s (1,70 km/h) | 18.61° / 18,61° | 1.80° / 1,80° |
| Least-squares slope, 11 fixes / Inclinação de mínimos quadrados, 11 posições | 10 s | 5 s / 5 s | 0.953 m/s (3.43 km/h) / 0,953 m/s (3,43 km/h) | 34.26° / 34,26° | 3.64° / 3,64° |
| Least-squares slope, 31 fixes / Inclinação de mínimos quadrados, 31 posições | 30 s | 15 s / 15 s | 0.201 m/s (0.72 km/h) / 0,201 m/s (0,72 km/h) | 8.16° / 8,16° | 0.77° / 0,77° |
| Least-squares slope, 61 fixes / Inclinação de mínimos quadrados, 61 posições | 60 s | 30 s / 30 s | 0.073 m/s (0.26 km/h) / 0,073 m/s (0,26 km/h) | 2.97° / 2,97° | 0.28° / 0,28° |
| Difference, errors 90% correlated / Diferença, erros 90% correlacionados | 10 s | 5 s / 5 s | 0.447 m/s (1.61 km/h) / 0,447 m/s (1,61 km/h) | 17.72° / 17,72° | 1.71° / 1,71° |

Reading: a 1 Hz difference of 10 m fixes is not a speedometer — 14.14 m/s of noise, about 51 km/h — and even a 10 s difference leaves 1.41 m/s. Slope averaging over the same 10 s window does better (0.95 m/s) because it uses every fix, and a 30 s window reaches 0.20 m/s, but that estimate describes where the user was heading 15 s ago and assumes near-constant velocity across the window: at a junction, a stop or a turn it is precisely wrong with small stated noise. Heading inherits sigma_v / speed, so it is worst exactly where pedestrians need it: the 30 s slope still leaves 8.16° at walking speed against 0.77° in a vehicle. Slowly varying common bias (90% correlated errors) partly cancels in a difference, which helps in practice, but that cancellation is a property of the local error process and cannot be promised in advance. Consequences for the plan: velocity and heading are specified separately from position, with method (range-rate/Doppler where the radio supports it, sensor fusion, or filtered slope), window and estimate age declared; raw differencing of successive fixes is never displayed as speed; heading from velocity is shown only above a declared speed threshold, with compass/sensor heading below it; and pilot metrics include velocity and heading error against ground truth at pedestrian and vehicle speeds, not position alone.

Leitura: uma diferença a 1 Hz de posições de 10 m não é velocímetro — 14,14 m/s de ruído, cerca de 51 km/h — e mesmo uma diferença de 10 s deixa 1,41 m/s. A inclinação por média sobre a mesma janela de 10 s vai melhor (0,95 m/s) porque usa todas as posições, e uma janela de 30 s chega a 0,20 m/s, mas essa estimativa descreve para onde o usuário ia 15 s atrás e assume velocidade quase constante na janela: num cruzamento, numa parada ou numa curva ela é precisamente errada com ruído declarado pequeno. O rumo herda sigma_v / velocidade, logo é pior exatamente onde o pedestre precisa dele: a inclinação de 30 s ainda deixa 8,16° a pé contra 0,77° em veículo. Viés comum que varia devagar (erros 90% correlacionados) cancela em parte na diferença, o que ajuda na prática, mas esse cancelamento é propriedade do processo de erro local e não pode ser prometido de antemão. Consequências para o plano: velocidade e rumo são especificados separadamente da posição, com método (taxa de variação de distância/Doppler onde o rádio permitir, fusão com sensores ou inclinação filtrada), janela e idade da estimativa declaradas; diferença crua entre posições sucessivas nunca é exibida como velocidade; rumo derivado de velocidade só é mostrado acima de um limiar de velocidade declarado, com rumo de bússola/sensores abaixo dele; e as métricas do piloto incluem erro de velocidade e de rumo contra verdade de campo a pé e em veículo, não só posição.

## Cross-layer disagreement / Discordância entre camadas

Cross-layer comparison is the plan's answer to a coordinated spoof that leaves no residual inside one layer — but the comparison itself is noisy, because it subtracts two noisy fixes. This check is exact chi-square arithmetic: two independent 2-D fixes with per-axis sigmas a and b differ with per-axis sigma sqrt(a² + b²), the alarm radius is set for a 0.1% false-alarm rate, and a fixed spoof offset in one layer is detected with the noncentral chi-square (2 degrees of freedom) probability shown. "Averaged" divides the difference sigma by sqrt(N), which holds only for errors independent across comparisons. Sigmas are assumptions for sensitivity, not measurements of any real layer.

A comparação entre camadas é a resposta do plano a um spoofing coordenado que não deixa resíduo dentro de uma camada — mas a própria comparação é ruidosa, porque subtrai duas posições ruidosas. Esta verificação é aritmética exata de qui-quadrado: duas posições 2D independentes com sigmas por eixo a e b diferem com sigma por eixo sqrt(a² + b²), o raio de alarme é fixado para alarme falso de 0,1%, e um deslocamento fixo de falsificação numa camada é detectado com a probabilidade de qui-quadrado não central (2 graus de liberdade) mostrada. "Média" divide o sigma da diferença por sqrt(N), o que só vale para erros independentes entre comparações. Sigmas são premissas para sensibilidade, não medições de camada real.

| Layer sigmas / Sigmas das camadas | Spoof offset / Deslocamento falsificado | Comparisons averaged / Comparações em média | Difference sigma / Sigma da diferença | Alarm radius / Raio de alarme | Detection / Detecção | Offset for 90% detection / Deslocamento p/ 90% de detecção |
|---|---:|---:|---:|---:|---:|---:|
| 10 m / 10 m | 30 m | 1 | 14.14 m / 14,14 m | 52.57 m / 52,57 m | 7.84% / 7,84% | 69.02 m / 69,02 m |
| 10 m / 10 m | 50 m | 1 | 14.14 m / 14,14 m | 52.57 m / 52,57 m | 48.34% / 48,34% | 69.02 m / 69,02 m |
| 10 m / 10 m | 100 m | 1 | 14.14 m / 14,14 m | 52.57 m / 52,57 m | 99.97% / 99,97% | 69.02 m / 69,02 m |
| 15 m / 15 m | 50 m | 1 | 21.21 m / 21,21 m | 78.85 m / 78,85 m | 11.72% / 11,72% | 103.53 m / 103,53 m |
| 15 m / 15 m | 100 m | 1 | 21.21 m / 21,21 m | 78.85 m / 78,85 m | 86.81% / 86,81% | 103.53 m / 103,53 m |
| 10 m / 30 m | 100 m | 1 | 31.62 m / 31,62 m | 117.54 m / 117,54 m | 34.21% / 34,21% | 154.33 m / 154,33 m |
| 10 m / 30 m | 200 m | 1 | 31.62 m / 31,62 m | 117.54 m / 117,54 m | 99.66% / 99,66% | 154.33 m / 154,33 m |
| 10 m / 10 m | 30 m | 10 | 4.47 m / 4,47 m | 16.62 m / 16,62 m | 99.90% / 99,90% | 21.83 m / 21,83 m |

Reading: cross-layer comparison catches gross spoofing, not budget-sized spoofing. Two 10 m layers need a 52.57 m disagreement radius just to keep false alarms at 0.1%, so a 30 m offset — the whole urban budget — is detected only 7.84% of the time in a single comparison, 50 m is a coin flip (48.34%), and 90% detection requires about 69 m. Coarser layers are blunter: 15 m against 15 m needs about 104 m for 90%, and a 30 m coarse layer checking a 10 m layer needs about 154 m, detecting even a 100 m offset only 34.21% of the time. Averaging ten independent comparisons would catch 30 m at 99.90%, but that row is an independence promise, not a design: a slowly varying bias in either layer (multipath, ASF residual, datum shift) does not average away, the user moves during the window, and the two fixes must be aligned in time — one second of misalignment at 15 m/s already looks like a 15 m offset. Consequences for the plan: every cross-layer check publishes its minimum detectable offset at a stated false-alarm rate and detection probability, per layer pair and stratum; "layers agree" is never displayed as proof of correctness below that offset; time alignment of the compared fixes is part of the check; and small-offset integrity still needs authentication and ground control, because disagreement arithmetic cannot see a 30 m lie between 10 m layers.

Leitura: a comparação entre camadas pega falsificação grosseira, não falsificação do tamanho do orçamento. Duas camadas de 10 m precisam de um raio de discordância de 52,57 m só para manter o alarme falso em 0,1%, logo um deslocamento de 30 m — todo o orçamento urbano — é detectado só 7,84% das vezes numa comparação única, 50 m é cara ou coroa (48,34%) e 90% de detecção exige cerca de 69 m. Camadas mais grosseiras são mais cegas: 15 m contra 15 m precisa de cerca de 104 m para 90%, e uma camada grosseira de 30 m conferindo uma de 10 m precisa de cerca de 154 m, detectando até um deslocamento de 100 m só 34,21% das vezes. Média de dez comparações independentes pegaria 30 m com 99,90%, mas essa linha é uma promessa de independência, não um desenho: viés que varia devagar em qualquer camada (multipercurso, resíduo de ASF, deslocamento de datum) não some na média, o usuário se move durante a janela e as duas posições precisam estar alinhadas no tempo — um segundo de desalinhamento a 15 m/s já parece um deslocamento de 15 m. Consequências para o plano: cada checagem entre camadas publica seu deslocamento mínimo detectável com alarme falso e probabilidade de detecção declarados, por par de camadas e estrato; "as camadas concordam" nunca é exibido como prova de correção abaixo desse deslocamento; o alinhamento temporal das posições comparadas faz parte da checagem; e integridade contra deslocamentos pequenos continua exigindo autenticação e controle de solo, porque a aritmética da discordância não enxerga uma mentira de 30 m entre camadas de 10 m.

## Demonstrating rare-event targets / Demonstrar metas de evento raro

Accuracy percentiles and availability are different statistical animals. A percentile target is estimated from hundreds of fixes; an availability or integrity target is a claim that failures are rare, and rare claims are expensive to demonstrate. This check is exact binomial arithmetic at 95% confidence: with zero failures in n independent epochs, failure rates q with (1 − q)^n ≤ 0.05 are excluded, and allowing k failures uses the exact binomial cumulative. The calendar column counts one independent epoch per hour purely as an illustration — epochs must be independent, so consecutive seconds of one outage, or fixes along one route, count once, however many timestamps they carry.

Percentis de precisão e disponibilidade são animais estatísticos diferentes. Uma meta de percentil se estima com centenas de posições; uma meta de disponibilidade ou integridade é a afirmação de que falhas são raras, e afirmações raras são caras de demonstrar. Esta verificação é aritmética binomial exata com 95% de confiança: com zero falhas em n épocas independentes, taxas de falha q com (1 − q)^n ≤ 0,05 ficam excluídas, e permitir k falhas usa a acumulada binomial exata. A coluna de calendário conta uma época independente por hora só como ilustração — épocas precisam ser independentes, logo segundos consecutivos de uma queda, ou posições ao longo de uma rota, contam uma vez só, por mais carimbos de tempo que carreguem.

| Max failure rate / Taxa máxima de falha | Failures allowed / Falhas permitidas | Independent epochs needed / Épocas independentes necessárias | Days at 1 epoch/hour / Dias a 1 época/hora |
|---:|---:|---:|---:|
| 1% | 0 | 299 | 12.5 / 12,5 |
| 1% | 1 | 473 | 19.7 / 19,7 |
| 0.1% / 0,1% | 0 | 2,995 / 2.995 | 124.8 / 124,8 |
| 0.1% / 0,1% | 1 | 4,742 / 4.742 | 197.6 / 197,6 |
| 0.01% / 0,01% | 0 | 29,956 / 29.956 | 1,248.2 / 1.248,2 |
| 0.01% / 0,01% | 1 | 47,437 / 47.437 | 1,976.5 / 1.976,5 |
| 0.001% / 0,001% | 0 | 299,572 / 299.572 | 12,482.2 / 12.482,2 |
| 0.001% / 0,001% | 1 | 474,385 / 474.385 | 19,766.0 / 19.766,0 |

| Zero-failure run, 1 epoch/hour / Corrida sem falhas, 1 época/hora | Epochs / Épocas | Demonstrated max failure rate / Taxa máxima de falha demonstrada | Demonstrated min availability / Disponibilidade mínima demonstrada |
|---:|---:|---:|---:|
| 7 days / 7 dias | 168 | 1.7674% / 1,7674% | 98.2326% / 98,2326% |
| 30 days / 30 dias | 720 | 0.4152% / 0,4152% | 99.5848% / 99,5848% |
| 90 days / 90 dias | 2,160 / 2.160 | 0.1386% / 0,1386% | 99.8614% / 99,8614% |
| 365 days / 365 dias | 8,760 / 8.760 | 0.0342% / 0,0342% | 99.9658% / 99,9658% |

Reading: "no failure during the pilot" is weak evidence about rare rates. Thirty flawless days at one independent epoch per hour demonstrate only about 99.58% availability at 95% confidence — a service failing 0.4% of epochs would still pass such a pilot about one time in twenty by luck, and one failing 0.1% passes about half the time. Demonstrating 99.9% needs roughly four failure-free months of hourly epochs; 99.99% needs about 3.4 years, longer than the pilot phases themselves. Allowing one failure does not rescue the calendar: the required run grows by more than half. Sampling faster only helps if the extra epochs are genuinely independent, which outages, weather, interference and route correlation usually deny. Consequences for the plan: pilot advancement criteria must not require demonstrating 99.9% availability or 0.1% false-alarm rates inside a short pilot; those claims are staged — accuracy percentiles first, then continuous monitoring with a pre-registered epoch definition, published demonstrated bounds (not targets), and availability/integrity claims that strengthen only as failure-free epochs accumulate. The same arithmetic caps what any vendor or operator report can claim from a short trial, whoever runs it.

Leitura: "nenhuma falha durante o piloto" é evidência fraca sobre taxas raras. Trinta dias impecáveis a uma época independente por hora demonstram só cerca de 99,58% de disponibilidade com 95% de confiança — um serviço que falha em 0,4% das épocas ainda passaria num piloto assim cerca de uma vez em vinte por sorte, e um que falha 0,1% passa cerca de metade das vezes. Demonstrar 99,9% exige cerca de quatro meses sem falhas de épocas horárias; 99,99% exige cerca de 3,4 anos, mais que as próprias fases de piloto. Permitir uma falha não salva o calendário: a corrida necessária cresce mais da metade. Amostrar mais rápido só ajuda se as épocas extras forem genuinamente independentes, o que quedas, clima, interferência e correlação de rota normalmente negam. Consequências para o plano: critérios de avanço de piloto não podem exigir demonstrar 99,9% de disponibilidade ou 0,1% de alarme falso dentro de um piloto curto; essas afirmações são escalonadas — percentis de precisão primeiro, depois monitoramento contínuo com definição de época pré-registrada, limites demonstrados publicados (não metas) e afirmações de disponibilidade/integridade que só fortalecem conforme épocas sem falha se acumulam. A mesma aritmética limita o que qualquer relatório de fornecedor ou operadora pode afirmar a partir de um teste curto, seja quem for que o rode.

## Ground-truth error budget / Orçamento de erro da verdade de campo

A pilot never observes system error directly; it observes system error minus ground-truth error. This check is exact variance arithmetic: if both errors are independent, isotropic and roughly Gaussian per axis, variances add and every radial percentile scales by sqrt(1 + ratio²), where ratio is truth sigma over system sigma. The table reads that scaling against the plan's 30 m P80 target. Correlated truth (the same satellite signals the pilot replaces, worst in the urban canyon) and fixed truth bias (datum, surveyed-point offset, antenna lever arm) are outside this arithmetic and must be excluded by protocol; the last table adds the moving case, where a timestamp offset between truth and system looks like position error of speed × offset.

Um piloto nunca observa o erro do sistema diretamente; observa erro do sistema menos erro da verdade de campo. Esta verificação é aritmética exata de variância: se ambos os erros forem independentes, isotrópicos e aproximadamente gaussianos por eixo, as variâncias somam e todo percentil radial escala por sqrt(1 + razão²), onde razão é o sigma da verdade sobre o sigma do sistema. A tabela lê essa escala contra a meta de P80 de 30 m do plano. Verdade correlacionada (os mesmos sinais de satélite que o piloto substitui, pior no cânion urbano) e viés fixo da verdade (datum, deslocamento do ponto levantado, braço de antena) ficam fora dessa aritmética e precisam ser excluídos por protocolo; a última tabela soma o caso em movimento, onde um desalinhamento de carimbo de tempo entre verdade e sistema parece erro de posição de velocidade × atraso.

| Truth P80 / P80 da verdade | Truth/system ratio / Razão verdade/sistema | Observed P80 if system at 30 m target / P80 observado se o sistema estiver na meta de 30 m | Inflation / Inflação |
|---:|---:|---:|---:|
| 0 m | 0 | 30.00 m / 30,00 m | 0% |
| 3 m | 0.10 / 0,10 | 30.15 m / 30,15 m | 0.50% / 0,50% |
| 6 m | 0.20 / 0,20 | 30.59 m / 30,59 m | 1.98% / 1,98% |
| 9 m | 0.30 / 0,30 | 31.32 m / 31,32 m | 4.40% / 4,40% |
| 15 m | 0.50 / 0,50 | 33.54 m / 33,54 m | 11.80% / 11,80% |
| 22.5 m / 22,5 m | 0.75 / 0,75 | 37.50 m / 37,50 m | 25.00% / 25,00% |
| 30 m | 1.00 / 1,00 | 42.43 m / 42,43 m | 41.42% / 41,42% |

| Max inflation allowed / Inflação máxima permitida | Max truth/system ratio / Razão máxima verdade/sistema | Max truth P80 vs 30 m target / P80 máximo da verdade vs meta de 30 m |
|---:|---:|---:|
| 2% | 0.201 / 0,201 | 6.03 m / 6,03 m |
| 5% | 0.320 / 0,320 | 9.60 m / 9,60 m |
| 10% | 0.458 / 0,458 | 13.75 m / 13,75 m |

| Speed / Velocidade | Phantom error, 0.1 s offset / Erro fantasma, atraso de 0,1 s | 0.5 s / 0,5 s | 1 s |
|---:|---:|---:|---:|
| 5 km/h | 0.14 m / 0,14 m | 0.69 m / 0,69 m | 1.39 m / 1,39 m |
| 30 km/h | 0.83 m / 0,83 m | 4.17 m / 4,17 m | 8.33 m / 8,33 m |
| 60 km/h | 1.67 m / 1,67 m | 8.33 m / 8,33 m | 16.67 m / 16,67 m |
| 100 km/h | 2.78 m / 2,78 m | 13.89 m / 13,89 m | 27.78 m / 27,78 m |

Reading: ground truth is a budgeted instrument, not a free reference. Truth at 30% of the target already moves the verdict by 4.4%, truth at half the target by 11.8%, and truth as noisy as the system makes an exactly-at-target system read 42.43 m — the pilot then fails the service for the ruler's own error, or, with correlated truth, passes it for the same reason. Keeping the distortion under 5% against a 30 m target requires truth P80 of at most about 9.6 m in every stratum, including the urban canyon where satellite-derived truth is at its worst; that points to surveyed points, an independent reference, or static checkpoints, with declared datum and antenna lever arm, because a fixed truth bias does not shrink as the sample grows. In motion the clock is part of the ruler: 1 s of timestamp misalignment at 60 km/h is 16.67 m of phantom error, over half the budget, so truth and system timestamps must be aligned and the alignment declared per stratum. Consequences for the plan: each pilot stratum publishes its truth source, truth P80, datum/reference frame, lever arm and timestamp alignment next to the percentile it judges; a percentile measured against unbudgeted truth is reported as measuring the instrument, not the service.

Leitura: verdade de campo é um instrumento orçado, não uma referência gratuita. Verdade a 30% da meta já move o veredito em 4,4%, verdade a metade da meta em 11,8%, e verdade tão ruidosa quanto o sistema faz um sistema exatamente na meta ler 42,43 m — o piloto então reprova o serviço pelo erro da própria régua ou, com verdade correlacionada, aprova pelo mesmo motivo. Manter a distorção abaixo de 5% contra uma meta de 30 m exige P80 da verdade de no máximo cerca de 9,6 m em cada estrato, inclusive no cânion urbano, onde a verdade derivada de satélite está no seu pior; isso aponta para pontos levantados, referência independente ou pontos de controle estáticos, com datum e braço de antena declarados, porque viés fixo da verdade não encolhe quando a amostra cresce. Em movimento, o relógio faz parte da régua: 1 s de desalinhamento de carimbo a 60 km/h são 16,67 m de erro fantasma, mais da metade do orçamento, logo os carimbos de verdade e sistema precisam estar alinhados e o alinhamento declarado por estrato. Consequências para o plano: cada estrato do piloto publica fonte de verdade, P80 da verdade, datum/referencial, braço de antena e alinhamento temporal ao lado do percentil que ela julga; percentil medido contra verdade não orçada é reportado como medindo o instrumento, não o serviço.

## Effective pilot sample size / Tamanho efetivo de amostra do piloto

The pilot sample-size check requires 246 independent positions per stratum for a P80 estimate within ±5 points at 95% confidence. Fixes logged at 1 Hz along one route are not independent: multipath, geometry and atmosphere change slowly, so consecutive errors correlate. This check is exact arithmetic under an assumed AR(1) neighbour correlation rho — an assumption to be measured per stratum, device and speed, not a field result. The variance inflation of a mean is (1+rho)/(1-rho) minus a finite-sample term; effective sample size is the raw count divided by that factor, and the confidence interval widens by its square root. The spatial table reads the same point with an assumed exponential correlation length L (rho = exp(-spacing/L)).

A verificação de amostra do piloto exige 246 posições independentes por estrato para estimar o P80 a ±5 pontos com 95% de confiança. Posições registradas a 1 Hz numa mesma rota não são independentes: multipercurso, geometria e atmosfera mudam devagar, logo erros consecutivos são correlacionados. Esta verificação é aritmética exata sob correlação vizinha AR(1) assumida rho — premissa a medir por estrato, aparelho e velocidade, não resultado de campo. A inflação de variância de uma média é (1+rho)/(1-rho) menos um termo de amostra finita; o tamanho efetivo é a contagem bruta dividida por esse fator, e o intervalo de confiança alarga pela raiz quadrada dele. A tabela espacial lê o mesmo ponto com comprimento de correlação exponencial assumido L (rho = exp(-espaçamento/L)).

| Neighbour correlation rho / Correlação vizinha rho | Effective positions in 3,600 raw fixes (1 h at 1 Hz) / Posições efetivas em 3.600 brutas (1 h a 1 Hz) | Interval width multiplier / Multiplicador da largura do intervalo | Raw fixes for 246 effective / Posições brutas para 246 efetivas | Route at 30 km/h / Rota a 30 km/h |
|---:|---:|---:|---:|---:|
| 0 | 3,600.0 / 3.600,0 | 1.00 / 1,00 | 246 | 2.0 km / 2,0 km |
| 0.5 / 0,5 | 1,200.4 / 1.200,4 | 1.73 / 1,73 | 737 | 6.1 km / 6,1 km |
| 0.8 / 0,8 | 400.5 / 400,5 | 3.00 / 3,00 | 2,210 / 2.210 | 18.4 km / 18,4 km |
| 0.9 / 0,9 | 190.0 / 190,0 | 4.35 / 4,35 | 4,665 / 4.665 | 38.9 km / 38,9 km |
| 0.95 / 0,95 | 92.8 / 92,8 | 6.23 / 6,23 | 9,575 / 9.575 | 79.8 km / 79,8 km |
| 0.99 / 0,99 | 18.6 / 18,6 | 13.91 / 13,91 | 48,855 / 48.855 | 407.1 km / 407,1 km |

| Assumed correlation length / Comprimento de correlação assumido | Spacing for residual correlation 0.1 / Espaçamento para correlação residual 0,1 | Route for 246 kept positions / Rota para 246 posições mantidas |
|---:|---:|---:|
| 25 m | 58 m | 14.1 km / 14,1 km |
| 50 m | 115 m | 28.2 km / 28,2 km |
| 100 m | 230 m | 56.4 km / 56,4 km |
| 200 m | 461 m | 112.8 km / 112,8 km |

Reading: an hour of 1 Hz logging looks like 3,600 samples and can be worth fewer than twenty. At neighbour correlation 0.9 the same hour is about 190 effective positions — still short of the 246 a ±5-point P80 claim needs — and the interval is 4.35 times wider than the raw count advertises; at 0.99, reaching the target at 30 km/h is a 407.1 km route per stratum, not an afternoon drive. Thinning to near-independent fixes does not dodge the cost, it just states it in kilometres: at an assumed 100 m correlation length, 230 m spacing and a 56.4 km route per stratum. Rho and correlation length are properties of the stratum, device and speed, so no universal constant rescues the design. Consequences for the plan: each pilot stratum estimates autocorrelation from its own residuals, publishes effective sample size next to every percentile (or pre-registers thinning/block resampling), and sizes routes by effective length; a percentile backed by raw fix counts alone is reported as unproven, however many hours were logged.

Leitura: uma hora de registro a 1 Hz parece 3.600 amostras e pode valer menos de vinte. Com correlação vizinha de 0,9, a mesma hora são cerca de 190 posições efetivas — ainda abaixo das 246 que uma afirmação de P80 a ±5 pontos exige — e o intervalo é 4,35 vezes mais largo que a contagem bruta anuncia; a 0,99, chegar à meta a 30 km/h é uma rota de 407,1 km por estrato, não uma volta de tarde. Desbastar até posições quase independentes não evita o custo, só o declara em quilômetros: com comprimento de correlação assumido de 100 m, espaçamento de 230 m e rota de 56,4 km por estrato. Rho e comprimento de correlação são propriedades do estrato, do aparelho e da velocidade, logo nenhuma constante universal salva o desenho. Consequências para o plano: cada estrato do piloto estima a autocorrelação dos próprios resíduos, publica o tamanho efetivo de amostra ao lado de cada percentil (ou pré-registra desbaste/re-amostragem em blocos) e dimensiona rotas pelo comprimento efetivo; percentil sustentado só por contagem bruta de posições é reportado como não comprovado, por muitas horas que tenham sido registradas.

## ASF correction-grid spacing / Espaçamento da grade de correção de ASF

The ASF check showed the 10–20 m eLoran target needs a residual of a few tens of nanoseconds after correction grids. This check asks what survey-grid spacing delivers that residual by interpolation alone. The residual field is modelled as stationary with assumed sigma (200 ns around the regional mean — an assumption, since published uncorrected ASF varies by microseconds), assumed correlation length L, and two correlation shapes: Gaussian exp(-(h/L)²) for a smooth field, exponential exp(-h/L) for a rough one. At the centre of a square cell, bilinear interpolation is the mean of the four corners, and its error variance is exact under the assumed covariance. Survey points assume a 100,000 km² pilot area; each point measures every receivable station at once.

A verificação de ASF mostrou que a meta eLoran de 10–20 m exige resíduo de poucas dezenas de nanossegundos após as grades de correção. Esta verificação pergunta qual espaçamento de grade de levantamento entrega esse resíduo só por interpolação. O campo residual é modelado como estacionário, com sigma assumido (200 ns em torno da média regional — premissa, pois o ASF publicado sem correção varia em microssegundos), comprimento de correlação assumido L e duas formas de correlação: gaussiana exp(-(h/L)²) para campo suave, exponencial exp(-h/L) para campo áspero. No centro de uma célula quadrada, a interpolação bilinear é a média dos quatro cantos, e sua variância de erro é exata sob a covariância assumida. Os pontos de levantamento supõem área piloto de 100.000 km²; cada ponto mede todas as estações recebíveis de uma vez.

| Correlation length L / Comprimento de correlação L | Budget / Orçamento | Max spacing, smooth field / Espaçamento máximo, campo suave | Survey points per 100,000 km² (smooth) / Pontos por 100.000 km² (suave) | Max spacing, rough field / Espaçamento máximo, campo áspero |
|---:|---:|---:|---:|---:|
| 10 km | 20 ns | 3.87 km / 3,87 km | 6,692 / 6.692 | 0.18 km / 0,18 km |
| 10 km | 30 ns | 4.80 km / 4,80 km | 4,333 / 4.333 | 0.40 km / 0,40 km |
| 25 km | 20 ns | 9.66 km / 9,66 km | 1,071 / 1.071 | 0.45 km / 0,45 km |
| 25 km | 30 ns | 12.01 km / 12,01 km | 693 | 1.00 km / 1,00 km |
| 50 km | 20 ns | 19.33 km / 19,33 km | 268 | 0.89 km / 0,89 km |
| 50 km | 30 ns | 24.02 km / 24,02 km | 173 | 2.01 km / 2,01 km |
| 100 km | 20 ns | 38.66 km / 38,66 km | 67 | 1.78 km / 1,78 km |
| 100 km | 30 ns | 48.04 km / 48,04 km | 43 | 4.01 km / 4,01 km |

| Spacing at L = 50 km / Espaçamento com L = 50 km | Interpolation sigma, smooth / Sigma de interpolação, suave | Interpolation sigma, rough / Sigma de interpolação, áspero |
|---:|---:|---:|
| 5 km | 1.41 ns / 1,41 ns | 47.32 ns / 47,32 ns |
| 10 km | 5.57 ns / 5,57 ns | 66.79 ns / 66,79 ns |
| 20 km | 21.33 ns / 21,33 ns | 93.78 ns / 93,78 ns |
| 40 km | 72.35 ns / 72,35 ns | 129.52 ns / 129,52 ns |

Reading: the shape of the field, not its sigma alone, budgets the survey. With the same assumed sigma (200 ns) and correlation length (50 km), a smooth field needs a survey point about every 19 km to interpolate to a 20 ns residual — a few hundred points for a pilot region — while a rough field needs one about every 0.9 km, over 400 times as many, which no pilot will survey. At a fixed 20 km spacing the interpolation sigma is about 21 ns if the field is smooth and about 94 ns if it is rough, already past the residual the 10–20 m target allows. Consequences for the plan: the eLoran pilot must measure the ASF variogram — sigma, correlation length and shape, per biome and season — before any correction-grid density or cost is promised; where the field is rough, conductivity-model prediction and differential reference stations must carry what survey density cannot, and the published accuracy claim must state which regime it was measured in.

Leitura: a forma do campo, não só o seu sigma, dimensiona o levantamento. Com o mesmo sigma assumido (200 ns) e o mesmo comprimento de correlação (50 km), um campo suave pede um ponto de levantamento a cada ~19 km para interpolar até resíduo de 20 ns — algumas centenas de pontos para uma região piloto —, enquanto um campo áspero pede um a cada ~0,9 km, mais de 400 vezes mais, o que nenhum piloto vai levantar. Com espaçamento fixo de 20 km, o sigma de interpolação é de ~21 ns se o campo for suave e de ~94 ns se for áspero, já além do resíduo que a meta de 10–20 m permite. Consequências para o plano: o piloto eLoran precisa medir o variograma do ASF — sigma, comprimento de correlação e forma, por bioma e estação do ano — antes de prometer densidade ou custo de grade de correção; onde o campo for áspero, predição por modelo de condutividade e estações diferenciais de referência precisam carregar o que a densidade de levantamento não carrega, e a afirmação de precisão publicada precisa declarar em qual regime foi medida.

## Mobile positioning load under crisis surge / Carga de posicionamento móvel em surto de crise

A GNSS outage makes everyone fall back at once, exactly when the mobile network may also be congested or degraded. Per-user methods (round-trip ranging, network-computed fixes) cost one transaction per user per fix, so demand is active users divided by fix interval; passive downlink measurement with broadcast assistance data costs a shared signal plus periodic assistance, independent of user count. Every capacity and message size below is a stated assumption for sensitivity — not a measurement of any operator or standard — and the queue multiplier is the exact M/M/1 mean-response factor 1 / (1 − utilisation), which diverges as demand approaches capacity.

Uma queda de GNSS faz todos migrarem ao mesmo tempo, justamente quando a rede móvel pode estar congestionada ou degradada. Métodos por usuário (ida e volta, posição calculada na rede) custam uma transação por usuário por posição, logo a demanda é usuários ativos divididos pelo intervalo de posição; medição passiva de descida com dados de assistência difundidos custa um sinal compartilhado mais assistência periódica, independente do número de usuários. Toda capacidade e tamanho de mensagem abaixo é premissa declarada para sensibilidade — não medição de operadora ou padrão — e o multiplicador de fila é o fator exato de resposta média M/M/1, 1 / (1 − utilização), que diverge quando a demanda se aproxima da capacidade.

| Active users / Usuários ativos | Fix interval / Intervalo | Fixes/s / Posições/s | Signalling at assumed 4 kB/fix / Sinalização a 4 kB assumidos/posição |
|---:|---:|---:|---:|
| 1,000 / 1.000 | 1 s | 1,000.00 / 1.000,00 | 32.00 Mbit/s / 32,00 Mbit/s |
| 1,000 / 1.000 | 10 s | 100.00 / 100,00 | 3.20 Mbit/s / 3,20 Mbit/s |
| 1,000 / 1.000 | 60 s | 16.67 / 16,67 | 0.53 Mbit/s / 0,53 Mbit/s |
| 10,000 / 10.000 | 1 s | 10,000.00 / 10.000,00 | 320.00 Mbit/s / 320,00 Mbit/s |
| 10,000 / 10.000 | 10 s | 1,000.00 / 1.000,00 | 32.00 Mbit/s / 32,00 Mbit/s |
| 10,000 / 10.000 | 60 s | 166.67 / 166,67 | 5.33 Mbit/s / 5,33 Mbit/s |
| 100,000 / 100.000 | 1 s | 100,000.00 / 100.000,00 | 3,200.00 Mbit/s / 3.200,00 Mbit/s |
| 100,000 / 100.000 | 10 s | 10,000.00 / 10.000,00 | 320.00 Mbit/s / 320,00 Mbit/s |
| 100,000 / 100.000 | 60 s | 1,666.67 / 1.666,67 | 53.33 Mbit/s / 53,33 Mbit/s |

| Active users per sector / Usuários ativos por setor | Fix interval / Intervalo | Demand vs assumed 20 fixes/s capacity / Demanda vs capacidade assumida de 20 posições/s | Sustainable interval / Intervalo sustentável | M/M/1 response multiplier / Multiplicador de resposta M/M/1 |
|---:|---:|---:|---:|---:|
| 100 | 1 s | 5.000× / 5,000× | 5 s | unstable / instável |
| 100 | 10 s | 0.500× / 0,500× | 5 s | 2.00 / 2,00 |
| 100 | 60 s | 0.083× / 0,083× | 5 s | 1.09 / 1,09 |
| 500 | 1 s | 25.000× / 25,000× | 25 s | unstable / instável |
| 500 | 10 s | 2.500× / 2,500× | 25 s | unstable / instável |
| 500 | 60 s | 0.417× / 0,417× | 25 s | 1.71 / 1,71 |
| 2,000 / 2.000 | 1 s | 100.000× / 100,000× | 100 s | unstable / instável |
| 2,000 / 2.000 | 10 s | 10.000× / 10,000× | 100 s | unstable / instável |
| 2,000 / 2.000 | 60 s | 1.667× / 1,667× | 100 s | unstable / instável |

Broadcast assistance at an assumed 10 kB every 60 s costs about 1.33 kbit/s, however many phones listen.

Assistência difundida a 10 kB assumidos a cada 60 s custa cerca de 1,33 kbit/s, ouça quem ouvir.

Reading: per-user positioning is a capacity service whose demand peaks exactly in the crisis it insures against. At the assumed sector capacity, a few hundred active users already force fix intervals of tens of seconds, thousands force minutes, and near saturation the queue punishes before the average does — at 50% utilisation mean response has already doubled. Broadcast/passive positioning does not scale with users at all, and on-device computation also keeps each fix from reporting the user's location to the network. Consequences for the plan: passive/broadcast with on-device computation is the default; per-user round-trip is reserved and prioritised for emergency, critical users and calibration; fix rate adapts to speed and need with sensors carrying between corrections; overload degrades to a declared coarse mode, never a silent queue; and the pilot load-tests real per-sector, per-technology capacity under simulated surge and publishes the sustainable users × interval envelope per stratum, because the assumed 20 fixes/s here is a placeholder to be replaced by measurement, not a specification.

Leitura: posicionamento por usuário é um serviço de capacidade cuja demanda tem pico exatamente na crise contra a qual ele segura. Na capacidade assumida por setor, algumas centenas de usuários ativos já forçam intervalos de dezenas de segundos, milhares forçam minutos, e perto da saturação a fila pune antes da média — a 50% de utilização a resposta média já dobrou. Posicionamento passivo/difundido não escala com usuários, e o cálculo no aparelho também evita que cada posição reporte a localização do usuário à rede. Consequências para o plano: passivo/difundido com cálculo no aparelho é o padrão; ida e volta por usuário fica reservada e priorizada para emergência, usuários críticos e calibração; a taxa de posição se adapta a velocidade e necessidade, com sensores carregando entre correções; sobrecarga degrada para modo grosseiro declarado, nunca fila silenciosa; e o piloto testa sob carga a capacidade real por setor e tecnologia em surto simulado e publica o envelope usuários × intervalo sustentável por estrato, porque os 20 posições/s assumidos aqui são um marcador a substituir por medição, não uma especificação.

## Age of the delivered fix / Idade da posição entregue

Accuracy figures describe the position at the measurement epoch. If the consumer treats that fix as "now" after an age t — queueing, network round-trip, computation, display — a user moving at speed v has moved v × t, so staleness alone spends the error budget. Timestamping the fix at its measurement epoch and extrapolating with the estimated velocity removes the v × t term; the residual is the manoeuvre term ½·a·t² for unmodelled acceleration a. Speeds, allocations and accelerations below are stated assumptions for sensitivity, not measurements.

Os números de precisão descrevem a posição na época da medição. Se quem consome trata essa posição como "agora" depois de uma idade t — fila, ida e volta na rede, cálculo, exibição —, um usuário a velocidade v já se moveu v × t, logo só o envelhecimento gasta o orçamento de erro. Carimbar a posição com a época da medição e extrapolar com a velocidade estimada remove o termo v × t; o resíduo é o termo de manobra ½·a·t² para aceleração não modelada a. Velocidades, alocações e acelerações abaixo são premissas declaradas para sensibilidade, não medições.

| Speed / Velocidade | Age 0.1 s / Idade 0,1 s | Age 0.5 s / Idade 0,5 s | Age 1 s / Idade 1 s | Age 2 s / Idade 2 s | Age 5 s / Idade 5 s |
|---:|---:|---:|---:|---:|---:|
| 5 km/h | 0.14 m / 0,14 m | 0.69 m / 0,69 m | 1.39 m / 1,39 m | 2.78 m / 2,78 m | 6.94 m / 6,94 m |
| 30 km/h | 0.83 m / 0,83 m | 4.17 m / 4,17 m | 8.33 m / 8,33 m | 16.67 m / 16,67 m | 41.67 m / 41,67 m |
| 60 km/h | 1.67 m / 1,67 m | 8.33 m / 8,33 m | 16.67 m / 16,67 m | 33.33 m / 33,33 m | 83.33 m / 83,33 m |
| 100 km/h | 2.78 m / 2,78 m | 13.89 m / 13,89 m | 27.78 m / 27,78 m | 55.56 m / 55,56 m | 138.89 m / 138,89 m |

| Speed / Velocidade | Max age for 5 m staleness allocation / Idade máxima para alocação de 5 m | Max age for 30 m / Idade máxima para 30 m |
|---:|---:|---:|
| 5 km/h | 3.60 s / 3,60 s | 21.60 s / 21,60 s |
| 30 km/h | 0.60 s / 0,60 s | 3.60 s / 3,60 s |
| 60 km/h | 0.30 s / 0,30 s | 1.80 s / 1,80 s |
| 100 km/h | 0.18 s / 0,18 s | 1.08 s / 1,08 s |

| Unmodelled acceleration / Aceleração não modelada | Residual at 1 s / Resíduo a 1 s | Residual at 2 s / Resíduo a 2 s | Residual at 5 s / Resíduo a 5 s |
|---:|---:|---:|---:|
| 1 m/s² | 0.50 m / 0,50 m | 2.00 m / 2,00 m | 12.50 m / 12,50 m |
| 2 m/s² | 1.00 m / 1,00 m | 4.00 m / 4,00 m | 25.00 m / 25,00 m |
| 5 m/s² | 2.50 m / 2,50 m | 10.00 m / 10,00 m | 62.50 m / 62,50 m |

Reading: at vehicle speeds the delivery pipeline, not the radio, can spend the whole budget — one second of age at 100 km/h is 27.78 m, nearly the entire 30 m urban target, before any measurement error, and a 5 m staleness allocation allows only 0.18–0.30 s of age at 60–100 km/h, which per-user network round-trips under surge queueing will not reliably meet. On foot the same second costs 1.39 m, so age budgets are per speed class, not global. Timestamp plus velocity extrapolation converts the linear v × t term into the quadratic manoeuvre residual — 4 m after 2 s at an assumed 2 m/s² — but hard braking at an assumed 5 m/s² leaves 62.5 m after 5 s, so extrapolation buys seconds, not minutes, and its uncertainty must grow with age. Consequences for the plan: every fix carries its measurement epoch, velocity and an uncertainty that grows with age; consumers extrapolate to their own epoch or reject fixes older than the speed-class age budget; on-device computation is preferred partly because it removes network age; and the pilot publishes the end-to-end age distribution (measurement to consumer) per stratum and speed class alongside accuracy at epoch, because accuracy without age is not the delivered accuracy.

Leitura: em velocidade de veículo, o caminho de entrega, não o rádio, pode gastar o orçamento inteiro — um segundo de idade a 100 km/h são 27,78 m, quase toda a meta urbana de 30 m, antes de qualquer erro de medição, e uma alocação de 5 m para envelhecimento permite só 0,18–0,30 s de idade a 60–100 km/h, o que idas e voltas por usuário sob fila de surto não cumprem com confiabilidade. A pé, o mesmo segundo custa 1,39 m, logo orçamentos de idade são por classe de velocidade, não globais. Carimbo de época mais extrapolação por velocidade converte o termo linear v × t no resíduo quadrático de manobra — 4 m após 2 s a 2 m/s² assumidos —, mas frenagem forte a 5 m/s² assumidos deixa 62,5 m após 5 s, logo extrapolação compra segundos, não minutos, e sua incerteza precisa crescer com a idade. Consequências para o plano: toda posição carrega época da medição, velocidade e incerteza que cresce com a idade; quem consome extrapola para a própria época ou rejeita posições mais velhas que o orçamento de idade da classe de velocidade; cálculo no aparelho é preferido também por remover a idade de rede; e o piloto publica a distribuição de idade ponta a ponta (medição até quem consome) por estrato e classe de velocidade junto da precisão na época, porque precisão sem idade não é a precisão entregue.

## Lifecycle cost, discounting and phased rollout / Custo de ciclo de vida, desconto e implantação faseada

Same published foreign unit costs as the eLoran cost sensitivity above (European 2020 reference: £4 million capital and £0.25 million/year per transmitter, £1 million and £0.1 million/year per control centre, two centres) — still not a Brazilian budget. Exact annuity arithmetic: capital at year 0, operations at the end of years 1–20, NPV = capital + operations × (1 − (1+r)^−20)/r, equivalent annual cost = NPV divided by the same annuity factor. Discount rates are stated assumptions for sensitivity; a Brazilian appraisal must choose its own rate and price Brazilian inputs.

Mesmos custos unitários estrangeiros publicados da sensibilidade de custo do eLoran acima (referência europeia de 2020: £ 4 milhões de capital e £ 0,25 milhão/ano por transmissor, £ 1 milhão e £ 0,1 milhão/ano por centro de controle, dois centros) — continua não sendo orçamento brasileiro. Aritmética exata de anuidade: capital no ano 0, operação ao fim dos anos 1–20, VPL = capital + operação × (1 − (1+r)^−20)/r, custo anual equivalente = VPL dividido pelo mesmo fator de anuidade. As taxas de desconto são premissas declaradas para sensibilidade; uma avaliação brasileira deve escolher a própria taxa e precificar insumos brasileiros.

| Stations / Estações | NPV at 0% / VPL a 0% | NPV at 3% / VPL a 3% | NPV at 6% / VPL a 6% | NPV at 10% / VPL a 10% | Operations share of NPV at 6% / Parcela da operação no VPL a 6% | Equivalent annual cost at 6% / Custo anual equivalente a 6% |
|---:|---:|---:|---:|---:|---:|---:|
| 12 | £114.00m / £ 114,00 milhões | £97.61m / £ 97,61 milhões | £86.70m / £ 86,70 milhões | £77.24m / £ 77,24 milhões | 42.33% / 42,33% | £7.56m/year / £ 7,56 milhões/ano |
| 25 | £231.00m / £ 231,00 milhões | £197.96m / £ 197,96 milhões | £175.98m / £ 175,98 milhões | £156.91m / £ 156,91 milhões | 42.04% / 42,04% | £15.34m/year / £ 15,34 milhões/ano |
| 44 | £402.00m / £ 402,00 milhões | £344.63m / £ 344,63 milhões | £306.46m / £ 306,46 milhões | £273.35m / £ 273,35 milhões | 41.92% / 41,92% | £26.72m/year / £ 26,72 milhões/ano |

| 25 stations at 6% / 25 estações a 6% | NPV / VPL | Full coverage / Cobertura plena |
|---|---:|---|
| All upfront / Tudo de uma vez | £175.98m / £ 175,98 milhões | Year 0 / Ano 0 |
| Five annual tranches of five stations / Cinco tranches anuais de cinco estações | £154.14m / £ 154,14 milhões | Year 4 / Ano 4 |

Reading: the undiscounted 20-year total overstates present cost by about a quarter at a 6% discount rate (£231 million undiscounted vs £175.98 million NPV for 25 stations), so quoting undiscounted totals inflates the ask; but operations are still about 42% of NPV at 6% (56% undiscounted), so approving capital while starving operations buys a decaying network — the budget must separate capital, operations and transition, with operations funded for the whole horizon, and the honest annual figure to compare against one day or week of national degradation is the equivalent annual cost (£15.34 million/year for 25 stations at 6% under this foreign reference), not the capital headline. Phasing the 25-station case in five annual tranches of five stations (control centres upfront, operations proportional to installed stations) cuts NPV by 12.41% but delivers full coverage four years later: phasing trades money for years of partial service, it is not a free saving, and any phased proposal must state the coverage delivered in each year alongside the saving.

Leitura: o total de 20 anos sem desconto superestima o custo presente em cerca de um quarto a 6% de desconto (£ 231 milhões sem desconto contra VPL de £ 175,98 milhões para 25 estações), logo citar totais sem desconto infla o pedido; mas a operação continua sendo cerca de 42% do VPL a 6% (56% sem desconto), logo aprovar capital e deixar a operação sem verba compra uma rede que decai — o orçamento deve separar capital, operação e transição, com operação financiada por todo o horizonte, e o número anual honesto para comparar com um dia ou uma semana de degradação nacional é o custo anual equivalente (£ 15,34 milhões/ano para 25 estações a 6% nesta referência estrangeira), não a manchete do capital. Fasear o caso de 25 estações em cinco tranches anuais de cinco estações (centros de controle no início, operação proporcional às estações instaladas) corta o VPL em 12,41%, mas entrega cobertura plena quatro anos depois: fasear troca dinheiro por anos de serviço parcial, não é economia gratuita, e qualquer proposta faseada deve declarar a cobertura entregue em cada ano junto da economia.

## Repair-time budget behind availability / Orçamento de tempo de reparo por trás da disponibilidade

The availability sensitivity above assumes each transmitter is up 95% or 99% of the time, but never says what that demands of repair. This is exact steady-state arithmetic: availability A = MTBF / (MTBF + MTTR), so mean repair time — detection, travel, fix and return to service included — must satisfy MTTR ≤ MTBF × (1 − A) / A, and the annual downtime budget is (1 − A) × 8,760 hours, which planned maintenance also spends. MTBF values, repair times and maintenance schedules are stated assumptions for sensitivity, not measured Brazilian figures.

A sensibilidade de disponibilidade acima assume cada transmissor no ar 95% ou 99% do tempo, mas nunca diz o que isso exige do reparo. Isto é aritmética exata de regime permanente: disponibilidade A = MTBF / (MTBF + MTTR), logo o tempo médio de reparo — detecção, deslocamento, conserto e retorno ao serviço incluídos — precisa satisfazer MTTR ≤ MTBF × (1 − A) / A, e o orçamento anual de indisponibilidade é (1 − A) × 8.760 horas, que a manutenção programada também gasta. Valores de MTBF, tempos de reparo e agendas de manutenção são premissas declaradas para sensibilidade, não números brasileiros medidos.

| Availability target / Meta de disponibilidade | Downtime budget / Orçamento de indisponibilidade | Max mean repair at assumed MTBF 30 days / Reparo médio máximo com MTBF assumido de 30 dias | 90 days / 90 dias | 180 days / 180 dias | 365 days / 365 dias |
|---:|---:|---:|---:|---:|---:|
| 95% | 438.00 h/year / 438,00 h/ano | 37.89 h / 37,89 h | 113.68 h / 113,68 h | 227.37 h / 227,37 h | 461.05 h / 461,05 h |
| 99% | 87.60 h/year / 87,60 h/ano | 7.27 h / 7,27 h | 21.82 h / 21,82 h | 43.64 h / 43,64 h | 88.48 h / 88,48 h |
| 99.9% / 99,9% | 8.76 h/year / 8,76 h/ano | 0.72 h / 0,72 h | 2.16 h / 2,16 h | 4.32 h / 4,32 h | 8.77 h / 8,77 h |
| 99.99% / 99,99% | 0.88 h/year / 0,88 h/ano | 0.07 h / 0,07 h | 0.22 h / 0,22 h | 0.43 h / 0,43 h | 0.88 h / 0,88 h |

| Mean repair at assumed MTBF 90 days / Reparo médio com MTBF assumido de 90 dias | Delivered availability per transmitter / Disponibilidade entregue por transmissor | Downtime / Indisponibilidade |
|---:|---:|---:|
| 4 h | 99.815% / 99,815% | 16.19 h/year / 16,19 h/ano |
| 24 h | 98.901% / 98,901% | 96.26 h/year / 96,26 h/ano |
| 72 h | 96.774% / 96,774% | 282.58 h/year / 282,58 h/ano |
| 168 h (one week / uma semana) | 92.784% / 92,784% | 632.16 h/year / 632,16 h/ano |

| Planned maintenance / Manutenção programada | Share of the 99% downtime budget / Parcela do orçamento de indisponibilidade de 99% | Share of the 99.9% budget / Parcela do orçamento de 99,9% |
|---:|---:|---:|
| 24 h/year (2 h/month) / 24 h/ano (2 h/mês) | 27.4% / 27,4% | 274.0% / 274,0% |
| 32 h/year (8 h/quarter) / 32 h/ano (8 h/trimestre) | 36.5% / 36,5% | 365.3% / 365,3% |
| 48 h/year (4 h/month) / 48 h/ano (4 h/mês) | 54.8% / 54,8% | 547.9% / 547,9% |
| 96 h/year (8 h/month) / 96 h/ano (8 h/mês) | 109.6% / 109,6% | 1,095.9% / 1.095,9% |

Reading: the 99% per-transmitter figure used above is a repair commitment in disguise. At an assumed 90-day MTBF it allows a mean repair of only 21.82 hours from detection to return to service; a three-day repair — plausible for a remote site reached by river or dirt road — delivers 96.77% per transmitter, and a week delivers 92.78%, worse than the 95% sensitivity case, which would then be the honest planning figure for that site class. Planned maintenance spends the same budget before any failure: 4 hours a month is 54.8% of the whole 99% budget and 8 hours a month exceeds it outright, so maintenance windows must be staggered across redundant transmitters and counted, never treated as free. And a 99.9% per-transmitter target allows 2.16 hours mean repair at the same MTBF, which no crewed dispatch to a remote site meets — that level has to come from redundancy above the minimum, on-site spares, autonomous restart and remote diagnosis, not from a percentage asserted without a repair plan. Consequences for the plan: every site class publishes assumed or measured MTBF, contracted mean repair time including travel, and planned-downtime hours, and the availability target is checked against that arithmetic before it is promised.

Leitura: o número de 99% por transmissor usado acima é um compromisso de reparo disfarçado. Com MTBF assumido de 90 dias, ele permite reparo médio de só 21,82 horas da detecção ao retorno ao serviço; um reparo de três dias — plausível para sítio remoto alcançado por rio ou estrada de terra — entrega 96,77% por transmissor, e uma semana entrega 92,78%, pior que o caso de sensibilidade de 95%, que passaria a ser o número honesto de planejamento para aquela classe de sítio. A manutenção programada gasta o mesmo orçamento antes de qualquer falha: 4 horas por mês são 54,8% de todo o orçamento de 99% e 8 horas por mês o excedem de saída, logo janelas de manutenção precisam ser escalonadas entre transmissores redundantes e contadas, nunca tratadas como gratuitas. E uma meta de 99,9% por transmissor permite 2,16 horas de reparo médio com o mesmo MTBF, o que nenhum deslocamento de equipe a sítio remoto cumpre — esse nível precisa vir de redundância acima do mínimo, sobressalentes no local, reinício autônomo e diagnóstico remoto, não de uma porcentagem afirmada sem plano de reparo. Consequências para o plano: cada classe de sítio publica MTBF assumido ou medido, tempo médio de reparo contratado incluindo deslocamento e horas de indisponibilidade programada, e a meta de disponibilidade é conferida contra essa aritmética antes de ser prometida.

## Backup-power autonomy / Autonomia de energia de reserva

The availability and repair-time sensitivities above assume a transmitter is up, but a grid outage is exactly the common cause that can take many sites down together in the crisis the network insures against. Exact energy arithmetic: energy = load × hours; fuel volume uses an assumed 0.27 litres per kWh for a small generator; battery mass uses an assumed 150 usable watt-hours per kilogram at pack level. Site loads, conversion figures and tank size are stated assumptions for sensitivity, not measured Brazilian figures and not a claim about any real transmitter's consumption.

As sensibilidades de disponibilidade e de tempo de reparo acima assumem um transmissor no ar, mas queda de rede é justamente a causa comum que pode derrubar vários sítios juntos na crise contra a qual a rede segura. Aritmética exata de energia: energia = carga × horas; o volume de combustível usa 0,27 litro por kWh assumidos para um gerador pequeno; a massa de bateria usa 150 watt-horas utilizáveis por quilograma assumidos em nível de pacote. Cargas de sítio, conversões e tamanho de tanque são premissas declaradas para sensibilidade, não números brasileiros medidos nem afirmação sobre o consumo de qualquer transmissor real.

| Assumed site load / Carga assumida do sítio | Autonomy / Autonomia | Energy / Energia | Fuel at assumed conversion / Combustível na conversão assumida | Battery mass at assumed density / Massa de bateria na densidade assumida |
|---:|---:|---:|---:|---:|
| 2 kW | 24 h | 48.0 kWh / 48,0 kWh | 13.0 litres / 13,0 litros | 0.32 tonnes / 0,32 tonelada |
| 2 kW | 72 h | 144.0 kWh / 144,0 kWh | 38.9 litres / 38,9 litros | 0.96 tonnes / 0,96 tonelada |
| 2 kW | 168 h (one week / uma semana) | 336.0 kWh / 336,0 kWh | 90.7 litres / 90,7 litros | 2.24 tonnes / 2,24 toneladas |
| 10 kW | 24 h | 240.0 kWh / 240,0 kWh | 64.8 litres / 64,8 litros | 1.60 tonnes / 1,60 tonelada |
| 10 kW | 72 h | 720.0 kWh / 720,0 kWh | 194.4 litres / 194,4 litros | 4.80 tonnes / 4,80 toneladas |
| 10 kW | 168 h (one week / uma semana) | 1,680.0 kWh / 1.680,0 kWh | 453.6 litres / 453,6 litros | 11.20 tonnes / 11,20 toneladas |
| 50 kW | 24 h | 1,200.0 kWh / 1.200,0 kWh | 324.0 litres / 324,0 litros | 8.00 tonnes / 8,00 toneladas |
| 50 kW | 72 h | 3,600.0 kWh / 3.600,0 kWh | 972.0 litres / 972,0 litros | 24.00 tonnes / 24,00 toneladas |
| 50 kW | 168 h (one week / uma semana) | 8,400.0 kWh / 8.400,0 kWh | 2,268.0 litres / 2.268,0 litros | 56.00 tonnes / 56,00 toneladas |

| Assumed 1,000-litre tank / Tanque assumido de 1.000 litros | Autonomy / Autonomia | Annual energy at that load / Energia anual nessa carga |
|---:|---:|---:|
| 2 kW | 1,851.9 h / 1.851,9 h | 17.52 MWh/year / 17,52 MWh/ano |
| 10 kW | 370.4 h / 370,4 h | 87.60 MWh/year / 87,60 MWh/ano |
| 50 kW | 74.1 h / 74,1 h | 438.00 MWh/year / 438,00 MWh/ano |

Reading: at the assumed conversions, batteries bridge hours and fuel bridges days. An assumed 10 kW site held up for 72 hours needs about 194 litres of fuel but 4.8 tonnes of battery; an assumed 50 kW site for a week needs about 2,268 litres and 56 tonnes of battery, which no site installs — so multi-day autonomy is a fuel-storage and resupply-logistics specification, and the same assumed 1,000-litre tank is a fortnight at 10 kW (370.4 hours) but only about three days at 50 kW (74.1 hours). Annual energy at these assumed loads (17.52–438.00 MWh/year) also belongs in the operations budget, not as an afterthought. Consequences for the plan: every site class publishes load, hours of autonomy without the grid, storage volume, resupply route and lead time under degraded access (flooded road, river-only), fuel rotation and periodic testing under real load, and a lower-load degraded mode where one exists; autonomy hours enter the common-cause availability arithmetic, because a network that dies with the grid insures against the wrong crisis.

Leitura: nas conversões assumidas, bateria faz ponte de horas e combustível faz ponte de dias. Um sítio assumido de 10 kW sustentado por 72 horas precisa de cerca de 194 litros de combustível, mas 4,8 toneladas de bateria; um sítio assumido de 50 kW por uma semana precisa de cerca de 2.268 litros e 56 toneladas de bateria, que nenhum sítio instala — logo autonomia de vários dias é especificação de armazenamento de combustível e logística de reabastecimento, e o mesmo tanque assumido de 1.000 litros é uma quinzena a 10 kW (370,4 horas), mas só cerca de três dias a 50 kW (74,1 horas). A energia anual nessas cargas assumidas (17,52–438,00 MWh/ano) também pertence ao orçamento de operação, não como lembrança tardia. Consequências para o plano: cada classe de sítio publica carga, horas de autonomia sem rede, volume de armazenamento, rota e prazo de reabastecimento com acesso degradado (estrada alagada, só rio), rodízio de combustível e teste periódico sob carga real, e modo degradado de menor carga quando houver; as horas de autonomia entram na aritmética de disponibilidade de causa comum, porque uma rede que morre com a rede elétrica segura contra a crise errada.

## Radio horizon and rural spacing / Horizonte de rádio e espaçamento rural

The mobile layer's rural reach is capped by geometry before power: a receiver cannot use a transmitter below its radio horizon, and a fix needs several transmitters in range at once — four at minimum for pseudoranges, six for redundancy. This is exact geometry under the standard 4/3-Earth refraction model: horizon distance from height h is √(2·R_eff·h + h²), tower and receiver horizons add, and on a square grid of spacing s the mean transmitter count inside radius R is π·R²/s², which caps s for any target mean count. Tower heights, the 1.5 m receiver height and the usable-radius fractions are stated assumptions for sensitivity, not a survey of any real network; the horizon is a ceiling, since terrain, Fresnel clearance, link budget and non-line-of-sight paths all shrink the usable radius below it.

O alcance rural da camada móvel é limitado pela geometria antes da potência: um receptor não usa um transmissor abaixo do seu horizonte de rádio, e uma posição exige vários transmissores ao alcance ao mesmo tempo — quatro no mínimo para pseudodistâncias, seis para redundância. Isto é geometria exata no modelo padrão de refração com raio terrestre efetivo de 4/3: a distância do horizonte a partir da altura h é √(2·R_eff·h + h²), os horizontes da torre e do receptor se somam, e numa grade quadrada de espaçamento s a contagem média de transmissores dentro do raio R é π·R²/s², o que limita s para qualquer contagem média alvo. Alturas de torre, a altura de receptor de 1,5 m e as frações de raio utilizável são premissas declaradas para sensibilidade, não levantamento de nenhuma rede real; o horizonte é um teto, pois terreno, folga de Fresnel, orçamento de enlace e caminhos sem visada encolhem o raio utilizável abaixo dele.

| Assumed tower height / Altura assumida da torre | Combined horizon, receiver at 1.5 m / Horizonte combinado, receptor a 1,5 m | Max grid spacing, mean of 6 in range, 100% of horizon usable / Espaçamento máximo da grade, média de 6 ao alcance, 100% do horizonte utilizável | 70% usable / 70% utilizável | 50% usable / 50% utilizável | Sites per 100,000 km² at 50% usable / Sítios por 100.000 km² a 50% utilizável |
|---:|---:|---:|---:|---:|---:|
| 10 m | 18.08 km / 18,08 km | 13.08 km / 13,08 km | 9.16 km / 9,16 km | 6.54 km / 6,54 km | 2,336.4 / 2.336,4 |
| 30 m | 27.62 km / 27,62 km | 19.99 km / 19,99 km | 13.99 km / 13,99 km | 9.99 km / 9,99 km | 1,001.1 / 1.001,1 |
| 50 m | 34.19 km / 34,19 km | 24.74 km / 24,74 km | 17.32 km / 17,32 km | 12.37 km / 12,37 km | 653.4 / 653,4 |
| 100 m | 46.27 km / 46,27 km | 33.48 km / 33,48 km | 23.43 km / 23,43 km | 16.74 km / 16,74 km | 356.9 / 356,9 |

Reading: even under the impossible assumption that the whole horizon is usable, an assumed 30 m tower caps spacing at about 20.0 km for a mean of six transmitters in range (about 250 sites per 100,000 km²; the bare minimum of four allows about 24.5 km, with no redundancy). At an assumed 50% usable fraction — terrain and link budget doing what they do — spacing halves to about 10.0 km and the site count quadruples to about 1,001 per 100,000 km². Height helps only with the square root: a 100 m tower, more than three times taller, stretches the horizon only from 27.62 km to 46.27 km. And a mean count is not a guarantee: grid edges, corridors and angular spread leave places below the mean, which the availability and geometry sensitivities above already tax. Consequences for the plan: rural coverage claims for the mobile layer must state assumed tower and receiver heights, the usable-radius evidence behind them (measured, per terrain class), and the resulting mean and worst-case transmitter count — a coverage radius quoted without heights and a count is not a positioning claim; where the arithmetic demands more sites than exist, the honest answer is another layer (eLoran, civil radio, offline maps and sensors), not a wider circle on a map.

Leitura: mesmo sob a premissa impossível de que o horizonte inteiro é utilizável, uma torre assumida de 30 m limita o espaçamento a cerca de 20,0 km para média de seis transmissores ao alcance (cerca de 250 sítios por 100.000 km²; o mínimo puro de quatro permite cerca de 24,5 km, sem redundância). A uma fração utilizável assumida de 50% — terreno e orçamento de enlace fazendo o que fazem — o espaçamento cai pela metade, para cerca de 10,0 km, e a contagem de sítios quadruplica, para cerca de 1.001 por 100.000 km². Altura ajuda só com a raiz quadrada: uma torre de 100 m, mais de três vezes mais alta, estica o horizonte só de 27,62 km para 46,27 km. E contagem média não é garantia: bordas da grade, corredores e abertura angular deixam lugares abaixo da média, que as sensibilidades de disponibilidade e geometria acima já cobram. Consequências para o plano: afirmações de cobertura rural da camada móvel devem declarar alturas assumidas de torre e receptor, a evidência de raio utilizável por trás delas (medida, por classe de terreno) e a contagem média e de pior caso de transmissores resultante — raio de cobertura citado sem alturas e sem contagem não é afirmação de posicionamento; onde a aritmética exige mais sítios do que existem, a resposta honesta é outra camada (eLoran, rádio civil, mapas offline e sensores), não um círculo maior no mapa.

## Offline map pack storage / Armazenamento de pacotes de mapa offline

Offline maps are a named layer of the plan, so their storage cost is part of the claim. This is exact tile geometry: at zoom z a standard web-map tile spans Earth circumference / 2^z at the equator, shrunk by cos(latitude) on the ground, so each zoom level quadruples the tile count for the same area; the pyramid column multiplies the top zoom by 4/3, the exact sum of all lower zooms. Areas (1,000 / 100,000 / 8,500,000 km²), the 15° latitude and the average compressed tile sizes are stated assumptions for sensitivity, not a measurement of any real pack: real tiles vary hugely (dense urban far larger than empty rural), bounding boxes include water and neighbouring territory, and a vector pack need not store every tile, so a real pack's measured bytes are the number that counts.

Mapas offline são uma camada nomeada do plano, logo o custo de armazenamento deles faz parte da afirmação. Isto é geometria exata de blocos (tiles): no zoom z, um bloco padrão de mapa web abrange circunferência da Terra / 2^z no equador, encolhido por cos(latitude) no solo, logo cada nível de zoom quadruplica a contagem de blocos da mesma área; a coluna da pirâmide multiplica o zoom máximo por 4/3, a soma exata de todos os zooms menores. Áreas (1.000 / 100.000 / 8.500.000 km²), a latitude de 15° e os tamanhos médios de bloco comprimido são premissas declaradas para sensibilidade, não medição de nenhum pacote real: blocos reais variam muito (urbano denso muito maior que rural vazio), caixas envolventes incluem água e território vizinho, e um pacote vetorial não precisa guardar todo bloco, logo os bytes medidos de um pacote real são o número que vale.

| Assumed area / Área assumida | Zoom 12, assumed 30 kB/tile, with pyramid / Zoom 12, 30 kB/bloco assumidos, com pirâmide | Zoom 14 / Zoom 14 | Zoom 16 / Zoom 16 |
|---:|---:|---:|---:|
| 1,000 km² / 1.000 km² | 0.000 GB / 0,000 GB | 0.007 GB / 0,007 GB | 0.115 GB / 0,115 GB |
| 100,000 km² / 100.000 km² | 0.045 GB / 0,045 GB | 0.717 GB / 0,717 GB | 11.465 GB / 11,465 GB |
| 8,500,000 km² / 8.500.000 km² | 3.807 GB / 3,807 GB | 60.909 GB / 60,909 GB | 974.549 GB / 974,549 GB |

Reading: at the assumed 30 kB per tile, a Brazil-scale assumed area fits a phone as a zoom-12 overview (about 2.86 GB at the top zoom, 3.81 GB with the pyramid) but not at street level: zoom 14 is about 45.68 GB (60.91 GB with the pyramid, about 1.52 million tiles), and even at an assumed 10 kB per tile it is about 15.23 GB — before any other application on the device, and far beyond a crisis-time download over the congested network the load sensitivity above describes. Tiered packs stay small by contrast: an assumed 100,000 km² region at zoom 14 is about 0.54 GB and an assumed 1,000 km² city at zoom 16 about 86 MB (0.115 GB with the pyramid). Consequences for the plan: offline maps are specified as tiered packs — national overview, regional mid-zoom, municipal and corridor high-zoom — pre-positioned and delta-updated before a crisis, each pack stating zoom range, area, measured bytes and data date, with the application declaring where coverage ends; an unqualified "offline map of Brazil" is not a specification.

Leitura: com os 30 kB por bloco assumidos, uma área assumida de escala Brasil cabe num celular como visão geral no zoom 12 (cerca de 2,86 GB no zoom máximo, 3,81 GB com a pirâmide), mas não em nível de rua: o zoom 14 dá cerca de 45,68 GB (60,91 GB com a pirâmide, cerca de 1,52 milhão de blocos), e mesmo com 10 kB por bloco assumidos dá cerca de 15,23 GB — antes de qualquer outro aplicativo no aparelho, e muito além de um download em plena crise pela rede congestionada que a sensibilidade de carga acima descreve. Pacotes escalonados, em contraste, ficam pequenos: uma região assumida de 100.000 km² no zoom 14 dá cerca de 0,54 GB e uma cidade assumida de 1.000 km² no zoom 16, cerca de 86 MB (0,115 GB com a pirâmide). Consequências para o plano: mapas offline são especificados como pacotes escalonados — visão nacional, região em zoom médio, município e corredor em zoom alto — pré-posicionados e atualizados por diferença antes da crise, cada pacote declarando faixa de zoom, área, bytes medidos e data dos dados, com o aplicativo declarando onde a cobertura acaba; um "mapa offline do Brasil" sem qualificação não é especificação.

## Handset battery endurance by mode / Autonomia de bateria do aparelho por modo

The plan promises a low-consumption emergency mode and battery reporting in pilots, so handset endurance is part of the claim. This is exact energy arithmetic: endurance hours = usable watt-hours / average watts, and a duty-cycled mode averages an assumed fix burst with assumed idle draw over the rest of the interval. The assumed 12 Wh usable battery and every power figure (2.5 W screen-on navigation, 0.4 W screen-off continuous positioning, 0.4 W for an assumed 5-second fix, 0.02 W idle) are stated assumptions for sensitivity, not measurements of any real handset: real draw varies with screen brightness, radio conditions, temperature, battery age and everything else the phone is doing, and the idle assumption dominates the duty-cycled rows.

O plano promete modo de emergência de baixo consumo e relato de bateria nos pilotos, logo a autonomia do aparelho faz parte da afirmação. Isto é aritmética exata de energia: horas de autonomia = watt-horas utilizáveis / watts médios, e um modo com ciclo de trabalho tira a média de um pulso de posição assumido com o consumo ocioso assumido no resto do intervalo. A bateria utilizável assumida de 12 Wh e cada potência (2,5 W navegação com tela acesa, 0,4 W posicionamento contínuo com tela apagada, 0,4 W por uma posição assumida de 5 segundos, 0,02 W ocioso) são premissas declaradas para sensibilidade, não medições de nenhum aparelho real: o consumo real varia com brilho da tela, condições de rádio, temperatura, idade da bateria e tudo o mais que o celular estiver fazendo, e a premissa ociosa domina as linhas com ciclo de trabalho.

| Mode / Modo | Assumed average power / Potência média assumida | Endurance on assumed 12 Wh / Autonomia nos 12 Wh assumidos |
|---|---:|---:|
| Screen-on navigation / Navegação com tela acesa | 2.5 W / 2,5 W | 4.8 h / 4,8 h |
| Screen-off continuous / Contínuo com tela apagada | 0.4 W / 0,4 W | 30.0 h / 30,0 h |
| Fix every 10 s / Posição a cada 10 s | 0.21 W / 0,21 W | 57.1 h (2.38 days) / 57,1 h (2,38 dias) |
| Fix every 30 s / Posição a cada 30 s | 0.083 W / 0,083 W | 144.0 h (6.00 days) / 144,0 h (6,00 dias) |
| Fix every 60 s / Posição a cada 60 s | 0.052 W / 0,052 W | 232.3 h (9.68 days) / 232,3 h (9,68 dias) |
| Fix every 300 s / Posição a cada 300 s | 0.026 W / 0,026 W | 455.7 h (18.99 days) / 455,7 h (18,99 dias) |

Reading: at the assumed figures the screen, not the positioning, is the load — screen-on navigation lasts about 4.8 hours and dies the same day, screen-off continuous positioning about 30 hours, and an assumed 5-second fix (about 0.556 mWh each) every 60 seconds about 232 hours, about 9.7 days, falling to about 57 hours at a 10-second interval. The interval is not a free saving: it trades directly against the dead-reckoning drift and position-age budgets above, so a long interval is a stationary or slow-moving mode, not navigation. Consequences for the plan: the emergency mode is screen-off and duty-cycled by default, waking the screen on demand or on movement, with the fix interval chosen per speed class; battery claims publish measured energy per fix and endurance hours at a stated starting charge, per mode and per device class in the pilot — never an unqualified "low consumption", and never from a full battery the user may not have when the crisis starts.

Leitura: nas premissas assumidas, a tela, não o posicionamento, é a carga — navegação com tela acesa dura cerca de 4,8 horas e morre no mesmo dia, posicionamento contínuo com tela apagada cerca de 30 horas, e uma posição assumida de 5 segundos (cerca de 0,556 mWh cada) a cada 60 segundos cerca de 232 horas, cerca de 9,7 dias, caindo para cerca de 57 horas num intervalo de 10 segundos. O intervalo não é economia gratuita: ele troca diretamente contra os orçamentos de deriva entre correções e de idade da posição acima, logo intervalo longo é modo parado ou de movimento lento, não navegação. Consequências para o plano: o modo de emergência é com tela apagada e ciclo de trabalho por padrão, acordando a tela sob demanda ou por movimento, com o intervalo de posição escolhido por classe de velocidade; afirmações de bateria publicam energia medida por posição e horas de autonomia com carga inicial declarada, por modo e por classe de aparelho no piloto — nunca um "baixo consumo" sem qualificação, e nunca a partir de uma bateria cheia que o usuário pode não ter quando a crise começa.

## Assistance-data staleness / Idade dos dados de assistência

Assistance data carries each transmitter's clock correction, and between refreshes the true clock drifts away from the broadcast value, so the range error grows linearly with correction age: error = c × drift × age, with 1 ppb of residual drift exactly 1 ns of clock error per second. Drift rates, budgets and ages are stated assumptions for sensitivity, not measurements of any real transmitter: real residuals depend on oscillator class, steering loop and temperature, and a well-steered transmitter may sit far below the worst row.

Os dados de assistência carregam a correção de relógio de cada transmissor e, entre atualizações, o relógio verdadeiro se afasta do valor difundido, logo o erro de distância cresce linearmente com a idade da correção: erro = c × deriva × idade, com 1 ppb de deriva residual exatamente 1 ns de erro de relógio por segundo. Derivas, orçamentos e idades são premissas declaradas para sensibilidade, não medições de nenhum transmissor real: resíduos reais dependem da classe do oscilador, da malha de controle e da temperatura, e um transmissor bem controlado pode ficar muito abaixo da pior linha.

| Assumed range budget / Orçamento de distância assumido | Budget in time / Orçamento em tempo | Max correction age at assumed 0.1 ppb / Idade máxima da correção a 0,1 ppb assumidos | 1 ppb / 1 ppb | 10 ppb / 10 ppb | 100 ppb / 100 ppb |
|---:|---:|---:|---:|---:|---:|
| 10 m / 10 m | 33.36 ns / 33,36 ns | 333.56 s / 333,56 s | 33.36 s / 33,36 s | 3.34 s / 3,34 s | 0.33 s / 0,33 s |
| 30 m / 30 m | 100.07 ns / 100,07 ns | 1,000.69 s / 1.000,69 s | 100.07 s / 100,07 s | 10.01 s / 10,01 s | 1.00 s / 1,00 s |

| Correction age at assumed 10 ppb / Idade da correção a 10 ppb assumidos | Clock error / Erro de relógio | Range error / Erro de distância |
|---:|---:|---:|
| 1 s / 1 s | 10 ns / 10 ns | 3.0 m / 3,0 m |
| 10 s / 10 s | 100 ns / 100 ns | 30.0 m / 30,0 m |
| 60 s / 60 s | 600 ns / 600 ns | 179.9 m / 179,9 m |
| 300 s / 300 s | 3,000 ns / 3.000 ns | 899.4 m / 899,4 m |

Reading: a 10 m range budget is only about 33.4 ns, so at an assumed 10 ppb residual drift a clock correction may age only about 3.3 seconds before it alone spends the budget, a one-minute-old correction is about 180 m of range error, and even the 30 m budget allows only about 10 seconds at 10 ppb; only sub-ppb residuals tolerate minute-scale refresh, which is a statement about oscillator and steering quality, not about the broadcast schedule alone. One honest softening: drift common to every transmitter is absorbed by the receiver clock-bias estimate and hurts the time output, not the position — the differential drift between transmitters is what spends the position budget. Consequences for the plan: each transmitter publishes differential residual drift and correction age together, every correction carries a validity epoch, refresh cadence is derived from the measured residual rather than fixed by habit, and the receiver discards or down-weights expired corrections instead of using them as if new; stale assistance without a timestamp is silent error, not redundancy.

Leitura: um orçamento de distância de 10 m é só cerca de 33,4 ns, logo a 10 ppb assumidos de deriva residual uma correção de relógio pode envelhecer só cerca de 3,3 segundos antes de consumir sozinha o orçamento, uma correção de um minuto vira cerca de 180 m de erro de distância, e mesmo o orçamento de 30 m permite só cerca de 10 segundos a 10 ppb; só resíduos abaixo de 1 ppb toleram atualização em escala de minutos, o que é uma afirmação sobre qualidade de oscilador e de controle, não só sobre o cronograma de difusão. Um alívio honesto: deriva comum a todos os transmissores é absorvida pelo viés de relógio estimado do receptor e prejudica a saída de tempo, não a posição — quem consome o orçamento de posição é a deriva diferencial entre transmissores. Consequências para o plano: cada transmissor publica deriva residual diferencial e idade da correção juntas, cada correção carrega época de validade, a cadência de atualização deriva do resíduo medido e não de hábito fixo, e o receptor descarta ou desvaloriza correções vencidas em vez de usá-las como se fossem novas; assistência velha sem carimbo é erro silencioso, não redundância.

## eLoran skywave separation / Separação da onda celeste do eLoran

The useful eLoran signal is the groundwave; when an ionospheric reflection is present (the night-time concern), a skywave copy arrives later by the extra path length of the reflected route. Flat-earth single-hop geometry gives that extra path exactly: 2×sqrt((d/2)² + h²) − d, for ground distance d and assumed reflection height h. Heights, distances and clean-window widths are stated assumptions for sensitivity, not measurements: the real reflection height and skywave strength vary with time, season and solar conditions, Earth curvature is ignored, and this says nothing about how strong the skywave is — only how much time separation geometry leaves the receiver to gate it out.

O sinal útil do eLoran é a onda de solo; quando há reflexão ionosférica (a preocupação noturna), uma cópia de onda celeste chega depois pelo comprimento extra do trajeto refletido. A geometria de salto único em Terra plana dá esse comprimento extra exatamente: 2×sqrt((d/2)² + h²) − d, para distância de solo d e altura de reflexão assumida h. Alturas, distâncias e larguras de janela limpa são premissas declaradas para sensibilidade, não medições: a altura real de reflexão e a força da onda celeste variam com hora, estação do ano e condições solares, a curvatura da Terra é ignorada, e isto não diz nada sobre a força da onda celeste — só quanto tempo de separação a geometria deixa para o receptor separá-la.

| Ground distance / Distância de solo | Skywave delay at assumed h=70 km / Atraso da onda celeste a h=70 km assumidos | h=90 km / h=90 km | h=110 km / h=110 km |
|---:|---:|---:|---:|
| 100 km / 100 km | 240.3 µs / 240,3 µs | 353.3 µs / 353,3 µs | 472.5 µs / 472,5 µs |
| 300 km / 300 km | 103.6 µs / 103,6 µs | 166.3 µs / 166,3 µs | 240.2 µs / 240,2 µs |
| 500 km / 500 km | 64.1 µs / 64,1 µs | 104.8 µs / 104,8 µs | 154.3 µs / 154,3 µs |
| 800 km / 800 km | 40.6 µs / 40,6 µs | 66.7 µs / 66,7 µs | 99.1 µs / 99,1 µs |
| 1,000 km / 1.000 km | 32.5 µs / 32,5 µs | 53.6 µs / 53,6 µs | 79.8 µs / 79,8 µs |
| 1,500 km / 1.500 km | 21.7 µs / 21,7 µs | 35.9 µs / 35,9 µs | 53.5 µs / 53,5 µs |

| Assumed clean groundwave window / Janela limpa de onda de solo assumida | Max radius at assumed h=70 km / Raio máximo a h=70 km assumidos | h=90 km / h=90 km | h=110 km / h=110 km |
|---:|---:|---:|---:|
| 30 µs / 30 µs | 1,085.1 km / 1.085,1 km | 1,796.7 km / 1.796,7 km | 2,686.3 km / 2.686,3 km |
| 50 µs / 50 µs | 646.3 km / 646,3 km | 1,073.3 km / 1.073,3 km | 1,607.0 km / 1.607,0 km |
| 100 µs / 100 µs | 311.9 km / 311,9 km | 525.4 km / 525,4 km | 792.2 km / 792,2 km |

Reading: separation shrinks with distance, so the far edge of coverage is exactly where groundwave and skywave are hardest to tell apart — at an assumed 90 km reflection height the skywave trails by about 353 µs at 100 km but only about 54 µs at 1,000 km and about 36 µs at 1,500 km, and a lower assumed reflection height separates less at every distance. Inverted, if a receiver design needs an assumed 50 µs of clean groundwave before the skywave arrives, geometry alone caps the usable radius near 1,073 km at that height (near 646 km at an assumed 70 km); an assumed 100 µs window caps it near 525 km. A coverage circle drawn from daytime or groundwave-only range therefore overstates the night service area. Consequences for the plan: day and night service radii are published separately, the reference receiver's gating window is a stated specification rather than a vendor detail, and the pilot measures the day/night difference in residual and availability per distance stratum, including season and solar conditions — accuracy measured only by day is not 24-hour accuracy, and station spacing sized on daytime range silently fails at night at the coverage edge.

Leitura: a separação encolhe com a distância, logo a borda distante da cobertura é exatamente onde onda de solo e onda celeste são mais difíceis de distinguir — com altura de reflexão assumida de 90 km a onda celeste atrasa cerca de 353 µs a 100 km, mas só cerca de 54 µs a 1.000 km e cerca de 36 µs a 1.500 km, e altura de reflexão assumida menor separa menos em toda distância. Invertendo, se um desenho de receptor precisa de 50 µs assumidos de onda de solo limpa antes da chegada da onda celeste, a geometria sozinha limita o raio utilizável a cerca de 1.073 km nessa altura (cerca de 646 km a 70 km assumidos); uma janela assumida de 100 µs limita a cerca de 525 km. Círculo de cobertura desenhado a partir de alcance diurno ou só de onda de solo, portanto, superestima a área de serviço noturna. Consequências para o plano: raios de serviço de dia e de noite são publicados separadamente, a janela de separação (gating) do receptor de referência é especificação declarada e não detalhe de fornecedor, e o piloto mede a diferença dia/noite de resíduo e disponibilidade por estrato de distância, incluindo estação do ano e condições solares — precisão medida só de dia não é precisão de 24 horas, e espaçamento de estações dimensionado pelo alcance diurno falha em silêncio à noite na borda da cobertura.

## eLoran groundwave attenuation / Atenuação da onda de solo do eLoran

The groundwave loses strength with distance twice over: geometric spreading (20×log10(d/d0) dB beyond a reference distance d0) and extra attenuation over the ground it travels, which depends on ground conductivity along the path — sea water and wet lowland carry the signal far, dry or rocky ground eats it. This model adds an assumed linear attenuation term (alpha dB per 100 km beyond d0) and solves for the radius where total loss spends an assumed field-strength margin above the receiver threshold at d0. Margin, reference distance and alpha values are stated assumptions for sensitivity, not measurements of Brazilian soil: real attenuation is not linear in distance, varies with season and moisture, and must be measured path by path before any radius is promised.

A onda de solo perde força com a distância duas vezes: espalhamento geométrico (20×log10(d/d0) dB além de uma distância de referência d0) e atenuação extra sobre o solo que atravessa, que depende da condutividade ao longo do trajeto — mar e baixada úmida carregam o sinal longe, solo seco ou rochoso consome o sinal. Este modelo soma um termo de atenuação linear assumido (alfa dB por 100 km além de d0) e resolve o raio em que a perda total consome uma margem assumida de intensidade de campo acima do limiar do receptor em d0. Margem, distância de referência e valores de alfa são premissas declaradas para sensibilidade, não medições de solo brasileiro: a atenuação real não é linear na distância, varia com estação do ano e umidade, e precisa ser medida trajeto a trajeto antes de qualquer raio ser prometido.

| Assumed attenuation / Atenuação assumida | Max radius (assumed 40 dB margin at 100 km) / Raio máximo (margem assumida de 40 dB a 100 km) | Station lower bound, triple coverage / Limite inferior de estações, cobertura tripla | Extra loss at assumed 1,000 km / Perda extra a 1.000 km assumidos | Power multiplier to hold 1,000 km / Multiplicador de potência para segurar 1.000 km |
|---:|---:|---:|---:|---:|
| 0 dB/100 km / 0 dB/100 km | 10,000.0 km / 10.000,0 km | 0.12 / 0,12 | 0.0 dB / 0,0 dB | 1.0× / 1,0× |
| 1 dB/100 km / 1 dB/100 km | 1,659.9 km / 1.659,9 km | 4.22 / 4,22 | 9.0 dB / 9,0 dB | 7.9× / 7,9× |
| 2 dB/100 km / 2 dB/100 km | 1,070.4 km / 1.070,4 km | 10.14 / 10,14 | 18.0 dB / 18,0 dB | 63.1× / 63,1× |
| 3 dB/100 km / 3 dB/100 km | 823.0 km / 823,0 km | 17.15 / 17,15 | 27.0 dB / 27,0 dB | 501.2× / 501,2× |
| 4 dB/100 km / 4 dB/100 km | 682.8 km / 682,8 km | 24.91 / 24,91 | 36.0 dB / 36,0 dB | 3,981.1× / 3.981,1× |

Reading: attenuation, not spreading, sets the radius — spreading alone would reach about 10,000 km under the assumed margin (a bound, not a coverage claim; its station bound below one station is the tell), while assumed attenuation of 1–4 dB/100 km caps the radius between about 1,660 km and about 683 km, and the triple-coverage station lower bound roughly doubles between the 2 and 4 dB/100 km assumptions (about 10 to about 25 stations). Power does not buy the radius back: holding an assumed 1,000 km target needs about 63× the spreading-only power at 2 dB/100 km and about 501× at 3 dB/100 km. Consequences for the plan: usable radius is published per path class (coast, wet lowland, dry interior, rocky shield), the pilot measures field strength along representative Brazilian paths per season, and station count and spacing are fixed only after that measurement — a national station count announced before Brazilian path attenuation is measured is a guess wearing a uniform, and spacing sized on coastal paths silently fails over dry interior ground.

Leitura: quem define o raio é a atenuação, não o espalhamento — espalhamento sozinho alcançaria cerca de 10.000 km sob a margem assumida (um limite, não promessa de cobertura; o limite de estações abaixo de uma entrega isso), enquanto atenuação assumida de 1–4 dB/100 km limita o raio entre cerca de 1.660 km e cerca de 683 km, e o limite inferior de estações com cobertura tripla quase dobra entre as premissas de 2 e 4 dB/100 km (cerca de 10 para cerca de 25 estações). Potência não compra o raio de volta: segurar um alvo assumido de 1.000 km pede cerca de 63× a potência do caso só-espalhamento a 2 dB/100 km e cerca de 501× a 3 dB/100 km. Consequências para o plano: raio utilizável publicado por classe de trajeto (litoral, baixada úmida, interior seco, escudo rochoso), piloto medindo intensidade de campo ao longo de trajetos brasileiros representativos por estação do ano, e contagem e espaçamento de estações fixados só depois dessa medição — número nacional de estações anunciado antes de medir a atenuação em trajetos brasileiros é chute com uniforme, e espaçamento dimensionado em trajetos costeiros falha em silêncio sobre solo seco do interior.

## Positioning bandwidth and thermal-noise floor / Largura de banda de posicionamento e piso de ruído térmico

For a flat occupied spectrum of width B, the RMS bandwidth is B/sqrt(12) and the Cramér-Rao bound on one-way range from delay estimation is c / (2π·B_rms·sqrt(2·SNR)), with SNR the post-correlation signal-to-noise ratio. Bandwidths and SNR values are stated assumptions for sensitivity, not measurements of any operator, band or handset: real spectra are not flat, real estimators do not reach the bound, and multipath/NLOS bias sits on top of this floor and usually dominates it. The bound is a floor, never a promised accuracy. Echoes closer together than about c/B in path length cannot be separated at any SNR, so they merge into bias.

Para espectro ocupado plano de largura B, a largura de banda RMS é B/sqrt(12) e o limite de Cramér-Rao da distância de ida a partir da estimativa de atraso é c / (2π·B_rms·sqrt(2·SNR)), com SNR a relação sinal-ruído pós-correlação. Larguras de banda e valores de SNR são premissas declaradas para sensibilidade, não medições de operadora, faixa ou aparelho: espectros reais não são planos, estimadores reais não atingem o limite, e o viés de multipercurso/NLOS fica por cima desse piso e em geral o domina. O limite é piso, nunca precisão prometida. Ecos com diferença de trajeto menor que cerca de c/B não se separam em SNR nenhum e se fundem em viés.

| Assumed bandwidth / Largura de banda assumida | Echo-separation scale c/B / Escala de separação de ecos c/B | CRLB range sigma at assumed −10 dB / Sigma de distância CRLB a −10 dB assumidos | 0 dB / 0 dB | 10 dB / 10 dB | 20 dB / 20 dB |
|---:|---:|---:|---:|---:|---:|
| 1.4 MHz / 1,4 MHz | 214.14 m / 214,14 m | 263.99 m / 263,99 m | 83.48 m / 83,48 m | 26.40 m / 26,40 m | 8.35 m / 8,35 m |
| 5 MHz / 5 MHz | 59.96 m / 59,96 m | 73.92 m / 73,92 m | 23.37 m / 23,37 m | 7.39 m / 7,39 m | 2.34 m / 2,34 m |
| 10 MHz / 10 MHz | 29.98 m / 29,98 m | 36.96 m / 36,96 m | 11.69 m / 11,69 m | 3.70 m / 3,70 m | 1.17 m / 1,17 m |
| 20 MHz / 20 MHz | 14.99 m / 14,99 m | 18.48 m / 18,48 m | 5.84 m / 5,84 m | 1.85 m / 1,85 m | 0.58 m / 0,58 m |
| 50 MHz / 50 MHz | 6.00 m / 6,00 m | 7.39 m / 7,39 m | 2.34 m / 2,34 m | 0.74 m / 0,74 m | 0.23 m / 0,23 m |
| 100 MHz / 100 MHz | 3.00 m / 3,00 m | 3.70 m / 3,70 m | 1.17 m / 1,17 m | 0.37 m / 0,37 m | 0.12 m / 0,12 m |

| Thermal-floor target / Alvo de piso térmico | Required bandwidth at assumed 0 dB / Largura de banda necessária a 0 dB assumidos | At assumed 10 dB / A 10 dB assumidos |
|---:|---:|---:|
| 30 m / 30 m | 3.90 MHz / 3,90 MHz | 1.23 MHz / 1,23 MHz |
| 10 m / 10 m | 11.69 MHz / 11,69 MHz | 3.70 MHz / 3,70 MHz |
| 3 m / 3 m | 38.96 MHz / 38,96 MHz | 12.32 MHz / 12,32 MHz |

Reading: thermal noise is not the binding constraint for wideband signals — at an assumed 20 MHz and 0 dB the floor is about 5.8 m, at 100 MHz about 1.2 m — but narrowband signals at low SNR cannot time their way to metres: an assumed 1.4 MHz at −10 dB floors near 264 m and even at 0 dB near 83 m, and a 10 m thermal floor needs about 11.7 MHz occupied at an assumed 0 dB while a 3 m floor needs about 39 MHz. Echo separation tells the same story from the multipath side: c/B is about 214 m at 1.4 MHz and about 15 m at 20 MHz, so reflections within that path difference are inseparable bias, not noise averaging can remove. Consequences for the plan: each stratum publishes occupied positioning bandwidth and post-correlation SNR actually delivered ("4G" or "5G" alone names neither), the thermal floor is a stated lower bound and never promised accuracy, and any metre-level claim from a narrowband, low-SNR signal is disproved by arithmetic before the pilot starts.

Leitura: ruído térmico não é a restrição que limita sinais de banda larga — a 20 MHz e 0 dB assumidos o piso é cerca de 5,8 m, a 100 MHz cerca de 1,2 m — mas sinal estreito com SNR baixo não cronometra até metros: 1,4 MHz assumidos a −10 dB têm piso perto de 264 m e mesmo a 0 dB perto de 83 m, e um piso térmico de 10 m pede cerca de 11,7 MHz ocupados a 0 dB assumidos, enquanto um de 3 m pede cerca de 39 MHz. A separação de ecos conta a mesma história pelo lado do multipercurso: c/B é cerca de 214 m a 1,4 MHz e cerca de 15 m a 20 MHz, logo reflexões dentro dessa diferença de trajeto são viés inseparável, não ruído que média remova. Consequências para o plano: cada estrato publica largura de banda ocupada de posicionamento e SNR pós-correlação efetivamente entregue ("4G" ou "5G" sozinhos não nomeiam nenhum dos dois), o piso térmico é limite inferior declarado e nunca precisão prometida, e afirmação de metros a partir de sinal estreito e SNR baixo está refutada pela aritmética antes de o piloto começar.

## Local jamming denial radius / Raio de negação por interferência local

Exact scaling arithmetic, not a propagation measurement. Start from an assumed scenario: a jammer of assumed reference power (1 W) denies service out to an assumed reference radius (10 km) against a weak reference signal. If the desired terrestrial signal arrives at the receiver stronger by an assumed margin of M dB, the same jammer must come closer by a factor 10^(−M/(10n)) to deliver the same jammer-to-signal ratio, where n is the assumed path-loss exponent (2 = free space; larger values stand for obstructed paths, where the jammer also fades faster). Restoring the original radius instead takes 10^(M/10) times the jammer power, independent of n. Margins, exponents, reference radius and reference power are stated assumptions for sensitivity, not measurements of any band, transmitter or receiver: real denial also depends on waveform, processing gain, antennas and terrain, and a jammer close enough beats any layer.

Aritmética exata de escala, não medição de propagação. Parte-se de um cenário assumido: um interferidor de potência de referência assumida (1 W) nega o serviço até um raio de referência assumido (10 km) contra um sinal fraco de referência. Se o sinal terrestre desejado chega ao receptor mais forte por uma margem assumida de M dB, o mesmo interferidor precisa se aproximar por um fator 10^(−M/(10n)) para entregar a mesma relação interferidor/sinal, onde n é o expoente assumido de perda de trajeto (2 = espaço livre; valores maiores representam trajetos obstruídos, onde o interferidor também atenua mais rápido). Restaurar o raio original pede, em vez disso, 10^(M/10) vezes a potência do interferidor, independente de n. Margens, expoentes, raio e potência de referência são premissas declaradas para sensibilidade, não medições de faixa, transmissor ou receptor: a negação real também depende de forma de onda, ganho de processamento, antenas e terreno, e um interferidor perto o bastante vence qualquer camada.

| Assumed desired-signal margin / Margem assumida do sinal desejado | Denial radius, exponent 2 / Raio de negação, expoente 2 | Exponent 3 / Expoente 3 | Exponent 4 / Expoente 4 | Denied area, exponent 2 / Área negada, expoente 2 | Jammer power multiplier to restore 10 km / Multiplicador de potência para restaurar 10 km |
|---:|---:|---:|---:|---:|---:|
| 0 dB / 0 dB | 10,000 m / 10.000 m | 10,000 m / 10.000 m | 10,000 m / 10.000 m | 314.16 km² / 314,16 km² | 1× / 1× |
| 20 dB / 20 dB | 1,000 m / 1.000 m | 2,154.43 m / 2.154,43 m | 3,162.28 m / 3.162,28 m | 3.14 km² / 3,14 km² | 100× / 100× |
| 40 dB / 40 dB | 100 m / 100 m | 464.16 m / 464,16 m | 1,000 m / 1.000 m | 0.03 km² / 0,03 km² | 10,000× / 10.000× |
| 60 dB / 60 dB | 10 m / 10 m | 100 m / 100 m | 316.23 m / 316,23 m | 0.0003 km² / 0,0003 km² | 1,000,000× / 1.000.000× |

| Target denial radius / Raio de negação alvo | Required jammer power at assumed 0 dB margin / Potência necessária a 0 dB assumidos | At assumed +40 dB / A +40 dB assumidos | At assumed +60 dB / A +60 dB assumidos |
|---:|---:|---:|---:|
| 100 m / 100 m | 0.0001 W / 0,0001 W | 1 W / 1 W | 100 W / 100 W |
| 1,000 m / 1.000 m | 0.01 W / 0,01 W | 100 W / 100 W | 10,000 W / 10.000 W |
| 10,000 m / 10.000 m | 1 W / 1 W | 10,000 W / 10.000 W | 1,000,000 W / 1.000.000 W |

Reading: a stronger terrestrial signal shrinks the deniable area, it does not abolish denial — against the assumed 10 km reference radius, an assumed +40 dB margin cuts the denial radius to about 100 m at exponent 2 (about 464 m at exponent 3, about 1 km at exponent 4) and the denied area from about 314 km² to about 0.03 km², while restoring the 10 km radius takes 10,000× the jammer power; an assumed +60 dB margin cuts the exponent-2 radius to about 10 m. Inverted, denying an assumed 1 km radius takes an assumed 0.01 W against the weak reference but about 100 W against a +40 dB signal and about 10 kW against +60 dB, under the same assumed reference. Consequences for the plan: each layer and stratum publishes the measured desired-signal margin and denial-radius scenarios with the exponent stated, interference detection/localisation and a degraded mode are requirements, and "terrestrial" is never presented as "immune" — the honest claim is that jamming a strong terrestrial layer is a local, power-hungry, findable event, not a regional outage from a pocket device.

Leitura: sinal terrestre mais forte encolhe a área negável, não elimina a negação — contra o raio de referência assumido de 10 km, uma margem assumida de +40 dB reduz o raio de negação para cerca de 100 m com expoente 2 (cerca de 464 m com expoente 3, cerca de 1 km com expoente 4) e a área negada de cerca de 314 km² para cerca de 0,03 km², enquanto restaurar o raio de 10 km pede 10.000× a potência do interferidor; uma margem assumida de +60 dB reduz o raio a cerca de 10 m com expoente 2. Invertendo, negar um raio assumido de 1 km pede 0,01 W assumidos contra a referência fraca, mas cerca de 100 W contra um sinal de +40 dB e cerca de 10 kW contra +60 dB, sob a mesma referência assumida. Consequências para o plano: cada camada e estrato publica a margem de sinal desejado medida e cenários de raio de negação com o expoente declarado, detecção/localização de interferência e modo degradado são requisitos, e "terrestre" nunca é apresentado como "imune" — a afirmação honesta é que interferir numa camada terrestre forte é evento local, faminto de potência e localizável, não apagão regional a partir de um aparelho de bolso.

## Two-way time-transfer asymmetry / Assimetria da transferência de tempo de ida e volta

Exact arithmetic, not a measurement of any fibre route or equipment. Two-way time transfer estimates clock offset assuming forward and reverse delays are equal; half their difference (the asymmetry) lands directly in the estimated offset. Assumed refractive index 1.47 converts fibre-length asymmetry to delay asymmetry (n·L/c); equipment asymmetry is stated directly in nanoseconds; the thermal row assumes separate fibres per direction and an assumed delay coefficient of 40 ps/km/K acting differentially — the same fibre used both ways shares most thermal delay and cancels it. All values are stated assumptions for sensitivity.

Aritmética exata, não medição de rota de fibra ou equipamento. A transferência de tempo de ida e volta estima o desvio do relógio supondo atrasos de ida e volta iguais; metade da diferença (a assimetria) cai direto no desvio estimado. O índice de refração assumido de 1,47 converte assimetria de comprimento de fibra em assimetria de atraso (n·L/c); a assimetria de equipamento é declarada direto em nanossegundos; a linha térmica supõe fibras separadas por sentido e coeficiente de atraso assumido de 40 ps/km/K agindo diferencialmente — a mesma fibra nos dois sentidos compartilha a maior parte do atraso térmico e o cancela. Todos os valores são premissas declaradas para sensibilidade.

| Assumed fibre asymmetry / Assimetria de fibra assumida | Delay asymmetry / Assimetria de atraso | Clock error (half) / Erro de relógio (metade) | Range equivalent / Equivalente de distância |
|---:|---:|---:|---:|
| 0 m / 0 m | 0 ns / 0 ns | 0 ns / 0 ns | 0 m / 0 m |
| 1 m / 1 m | 4.90 ns / 4,90 ns | 2.45 ns / 2,45 ns | 0.73 m / 0,73 m |
| 10 m / 10 m | 49.03 ns / 49,03 ns | 24.52 ns / 24,52 ns | 7.35 m / 7,35 m |
| 100 m / 100 m | 490.34 ns / 490,34 ns | 245.17 ns / 245,17 ns | 73.50 m / 73,50 m |
| 1,000 m / 1.000 m | 4,903.39 ns / 4.903,39 ns | 2,451.70 ns / 2.451,70 ns | 735.00 m / 735,00 m |

| Assumed equipment asymmetry / Assimetria de equipamento assumida | Clock error / Erro de relógio | Range equivalent / Equivalente de distância |
|---:|---:|---:|
| 20 ns / 20 ns | 10 ns / 10 ns | 3.00 m / 3,00 m |
| 100 ns / 100 ns | 50 ns / 50 ns | 14.99 m / 14,99 m |
| 200 ns / 200 ns | 100 ns / 100 ns | 29.98 m / 29,98 m |
| 1,000 ns / 1.000 ns | 500 ns / 500 ns | 149.90 m / 149,90 m |

| Range budget / Orçamento de distância | Time budget / Orçamento de tempo | Max fibre asymmetry / Assimetria máxima de fibra | Max equipment asymmetry / Assimetria máxima de equipamento |
|---:|---:|---:|---:|
| 3 m / 3 m | 10.01 ns / 10,01 ns | 4.08 m / 4,08 m | 20.01 ns / 20,01 ns |
| 10 m / 10 m | 33.36 ns / 33,36 ns | 13.61 m / 13,61 m | 66.71 ns / 66,71 ns |
| 30 m / 30 m | 100.07 ns / 100,07 ns | 40.82 m / 40,82 m | 200.14 ns / 200,14 ns |

| Assumed separate-fibre route × differential temperature / Rota assumida em fibras separadas × temperatura diferencial | Delay asymmetry / Assimetria de atraso | Clock error / Erro de relógio | Range equivalent / Equivalente de distância |
|---:|---:|---:|---:|
| 10 km × 1 K / 10 km × 1 K | 0.40 ns / 0,40 ns | 0.20 ns / 0,20 ns | 0.06 m / 0,06 m |
| 100 km × 1 K / 100 km × 1 K | 4.00 ns / 4,00 ns | 2.00 ns / 2,00 ns | 0.60 m / 0,60 m |
| 100 km × 10 K / 100 km × 10 K | 40.00 ns / 40,00 ns | 20.00 ns / 20,00 ns | 6.00 m / 6,00 m |
| 1,000 km × 1 K / 1.000 km × 1 K | 40.00 ns / 40,00 ns | 20.00 ns / 20,00 ns | 6.00 m / 6,00 m |
| 1,000 km × 10 K / 1.000 km × 10 K | 400.00 ns / 400,00 ns | 200.00 ns / 200,00 ns | 59.96 m / 59,96 m |

Reading: the asymmetry budget is metres of fibre, not kilometres of route — at the assumed index, 10 m of direction-to-direction fibre difference already costs about 24.5 ns (7.35 m equivalent) and 100 m costs 73.5 m, while a 10 m range budget tolerates only about 13.6 m of fibre asymmetry or about 66.7 ns of uncalibrated equipment asymmetry; separate fibres add a thermal term that reaches about 60 m equivalent on an assumed 1,000 km route with a 10 K differential. Consequences for the plan: every time link publishes a calibrated asymmetry budget (same-fibre bidirectional where possible, equipment delay calibration, re-measurement after any route, fibre or equipment change — a maintenance reroute silently rewrites the clock), continuous comparison against a second independent route or layer, and an alarm when asymmetry drift eats the budget; fibre time distribution without that budget cannot claim tens-of-nanoseconds synchronization.

Leitura: o orçamento de assimetria é de metros de fibra, não de quilômetros de rota — no índice assumido, 10 m de diferença de fibra entre sentidos já custam cerca de 24,5 ns (7,35 m equivalentes) e 100 m custam 73,5 m, enquanto um orçamento de distância de 10 m tolera só cerca de 13,6 m de assimetria de fibra ou cerca de 66,7 ns de assimetria de equipamento não calibrada; fibras separadas somam um termo térmico que chega a cerca de 60 m equivalentes numa rota assumida de 1.000 km com 10 K de diferença. Consequências para o plano: cada enlace de tempo publica orçamento de assimetria calibrado (mesma fibra bidirecional onde possível, calibração de atraso de equipamento, remedida após qualquer troca de rota, fibra ou equipamento — um desvio de manutenção reescreve o relógio em silêncio), comparação contínua contra uma segunda rota ou camada independente, e alarme quando a deriva de assimetria consome o orçamento; distribuição de tempo por fibra sem esse orçamento não pode afirmar sincronização de dezenas de nanossegundos.

## Receiver near-far dynamic range / Faixa dinâmica perto-longe do receptor

Exact scaling arithmetic, not a measurement of any handset, transmitter or band. A fix needs several transmitters at once, but the nearest can be far closer than the farthest still needed for geometry and redundancy. With assumed equal transmit power and assumed path-loss exponent n, the received-power spread is 10·n·log10(far/near) dB; converter bits use the ideal ~6.02 dB/bit (plus 1.76 dB) relation and exclude noise/fading headroom. Residual interference is the assumed near-far spread minus assumed code/time suppression. Real spreads also depend on transmit-power differences, antennas, shadowing and muting/power-control design.

Aritmética exata de escala, não medição de aparelho, transmissor ou faixa. A posição pede vários transmissores ao mesmo tempo, mas o mais próximo pode estar muito mais perto que o mais distante ainda necessário para geometria e redundância. Com potência transmitida igual assumida e expoente assumido de perda de trajeto n, a dispersão de potência recebida é 10·n·log10(distante/próximo) dB; os bits de conversor usam a relação ideal de ~6,02 dB/bit (mais 1,76 dB) e excluem margem de ruído/desvanecimento. A interferência residual é a dispersão perto-longe assumida menos a supressão assumida por código/tempo. Dispersões reais também dependem de diferenças de potência transmitida, antenas, sombreamento e desenho de silenciamento/controle de potência.

| Assumed far/near distance ratio / Razão de distâncias distante/próximo assumida | Spread, exponent 2 / Dispersão, expoente 2 | Exponent 3 / Expoente 3 | Exponent 3.5 / Expoente 3,5 | Exponent 4 / Expoente 4 | Converter bits at exponent 3.5 / Bits de conversor no expoente 3,5 |
|---:|---:|---:|---:|---:|---:|
| 10 / 10 | 20 dB / 20 dB | 30 dB / 30 dB | 35 dB / 35 dB | 40 dB / 40 dB | 6 / 6 |
| 30 / 30 | 29.54 dB / 29,54 dB | 44.31 dB / 44,31 dB | 51.70 dB / 51,70 dB | 59.08 dB / 59,08 dB | 9 / 9 |
| 100 / 100 | 40 dB / 40 dB | 60 dB / 60 dB | 70 dB / 70 dB | 80 dB / 80 dB | 12 / 12 |
| 300 / 300 | 49.54 dB / 49,54 dB | 74.31 dB / 74,31 dB | 86.70 dB / 86,70 dB | 99.08 dB / 99,08 dB | 15 / 15 |
| 1,000 / 1.000 | 60 dB / 60 dB | 90 dB / 90 dB | 105 dB / 105 dB | 120 dB / 120 dB | 18 / 18 |

| Dynamic-range budget / Orçamento de faixa dinâmica | Max distance ratio, exponent 2 / Razão máxima, expoente 2 | Exponent 3 / Expoente 3 | Exponent 3.5 / Expoente 3,5 | Exponent 4 / Expoente 4 |
|---:|---:|---:|---:|---:|
| 40 dB / 40 dB | 100 / 100 | 21.54 / 21,54 | 13.89 / 13,89 | 10 / 10 |
| 60 dB / 60 dB | 1,000 / 1.000 | 100 / 100 | 51.79 / 51,79 | 31.62 / 31,62 |
| 80 dB / 80 dB | 10,000 / 10.000 | 464.16 / 464,16 | 193.07 / 193,07 | 100 / 100 |

| Assumed suppression / Supressão assumida | Residual interference above far signal at assumed 70 dB near-far / Interferência residual acima do sinal distante a 70 dB perto-longe assumidos |
|---:|---:|
| 20 dB / 20 dB | 50 dB / 50 dB |
| 30 dB / 30 dB | 40 dB / 40 dB |
| 40 dB / 40 dB | 30 dB / 30 dB |
| 50 dB / 50 dB | 20 dB / 20 dB |
| 60 dB / 60 dB | 10 dB / 10 dB |

Reading: coverage counted in transmitters is not coverage usable by a receiver — at an assumed far/near ratio of 100 and exponent 3.5 the received-power spread is already 70 dB (about 12 converter bits before any noise or fading headroom), a 60 dB dynamic-range budget spans only about a 52× distance ratio at that exponent, and 40 dB of assumed code/time suppression still leaves the near transmitter's residual 30 dB above the far signal geometry needs. Consequences for the plan: each layer and stratum publishes the measured received-power spread between nearest and farthest usable transmitters, the receiver dynamic range and suppression/cancellation it requires, and the network mitigations (coordinated muting, power control, time separation) applied when the spread exceeds the budget; pilot strata report usable transmitters after near-far limits, not transmitters merely detectable one at a time.

Leitura: cobertura contada em transmissores não é cobertura utilizável por um receptor — com razão distante/próximo assumida de 100 e expoente 3,5, a dispersão de potência recebida já é de 70 dB (cerca de 12 bits de conversor antes de qualquer margem de ruído ou desvanecimento), um orçamento de faixa dinâmica de 60 dB alcança só cerca de 52× de razão de distâncias nesse expoente, e 40 dB de supressão assumida por código/tempo ainda deixam o resíduo do transmissor próximo 30 dB acima do sinal distante de que a geometria precisa. Consequências para o plano: cada camada e estrato publica a dispersão medida de potência recebida entre o transmissor utilizável mais próximo e o mais distante, a faixa dinâmica e a supressão/cancelamento exigidos do receptor, e as mitigações de rede (silenciamento coordenado, controle de potência, separação no tempo) aplicadas quando a dispersão passa do orçamento; os estratos do piloto reportam transmissores utilizáveis depois dos limites perto-longe, não transmissores apenas detectáveis um de cada vez.

## Indoor penetration loss / Perda de penetração em interiores

Exact scaling arithmetic, not a measurement of any building, band or handset. An assumed extra penetration loss L (dB) on every path shrinks the usable radius by 10^(−L/(10·n)) at assumed path-loss exponent n and the covered area — hence the mean usable-transmitter count at uniform density — by the square of that factor. The probability of keeping at least four usable transmitters (the 2D pseudorange minimum) is a Poisson count at the reduced mean, starting from an assumed outdoor mean of 10 and an assumed outdoor usable radius of 1,000 m; real sites cluster, so this is a sensitivity bound, not a survey. Compensation is 10^(L/10) in transmit power, or the same factor in averaging/integration time at fixed power from an assumed 0.1 s outdoor fix. Real penetration varies with material, floor, frequency and openings, and surviving paths are usually the reflected (NLOS) ones.

Aritmética exata de escala, não medição de edifício, faixa ou aparelho. Uma perda extra assumida de penetração L (dB) em cada trajeto encolhe o raio utilizável por 10^(−L/(10·n)) no expoente assumido de perda de trajeto n e a área coberta — logo a contagem média de transmissores utilizáveis a densidade uniforme — pelo quadrado desse fator. A probabilidade de manter pelo menos quatro transmissores utilizáveis (o mínimo 2D em pseudodistância) é uma contagem de Poisson na média reduzida, partindo de média externa assumida de 10 e raio utilizável externo assumido de 1.000 m; sítios reais se agrupam, portanto é limite de sensibilidade, não levantamento. A compensação é 10^(L/10) em potência transmitida, ou o mesmo fator em tempo de média/integração a potência fixa a partir de posição externa assumida de 0,1 s. A penetração real varia com material, andar, frequência e aberturas, e os trajetos que sobrevivem costumam ser os refletidos (NLOS).

| Assumed penetration loss / Perda de penetração assumida | Radius factor, exponent 3.5 / Fator de raio, expoente 3,5 | Usable radius / Raio utilizável | Area factor / Fator de área | Mean usable transmitters / Média de transmissores utilizáveis | P(at least 4 usable) / P(pelo menos 4 utilizáveis) |
|---:|---:|---:|---:|---:|---:|
| 0 dB / 0 dB | 1.0000 / 1,0000 | 1,000.0 m / 1.000,0 m | 1.0000 / 1,0000 | 10.000 / 10,000 | 98.97% / 98,97% |
| 10 dB / 10 dB | 0.5179 / 0,5179 | 517.9 m / 517,9 m | 0.2683 / 0,2683 | 2.683 / 2,683 | 28.21% / 28,21% |
| 20 dB / 20 dB | 0.2683 / 0,2683 | 268.3 m / 268,3 m | 0.0720 / 0,0720 | 0.720 / 0,720 | 0.63% / 0,63% |
| 30 dB / 30 dB | 0.1389 / 0,1389 | 138.9 m / 138,9 m | 0.0193 / 0,0193 | 0.193 / 0,193 | 0.00% / 0,00% |
| 40 dB / 40 dB | 0.0720 / 0,0720 | 72.0 m / 72,0 m | 0.0052 / 0,0052 | 0.052 / 0,052 | 0.00% / 0,00% |

| Assumed penetration loss / Perda de penetração assumida | P(at least 4), exponent 2 / P(pelo menos 4), expoente 2 | Exponent 3 / Expoente 3 | Exponent 3.5 / Expoente 3,5 | Exponent 4 / Expoente 4 | Compensation power factor / Fator de potência de compensação | Integration time at fixed power / Tempo de integração a potência fixa |
|---:|---:|---:|---:|---:|---:|---:|
| 0 dB / 0 dB | 98.97% / 98,97% | 98.97% / 98,97% | 98.97% / 98,97% | 98.97% / 98,97% | 1× / 1× | 0.10 s / 0,10 s |
| 10 dB / 10 dB | 1.90% / 1,90% | 17.18% / 17,18% | 28.21% / 28,21% | 38.91% / 38,91% | 10× / 10× | 1.00 s / 1,00 s |
| 20 dB / 20 dB | 0.00% / 0,00% | 0.13% / 0,13% | 0.63% / 0,63% | 1.90% / 1,90% | 100× / 100× | 10.00 s / 10,00 s |
| 30 dB / 30 dB | 0.00% / 0,00% | 0.00% / 0,00% | 0.00% / 0,00% | 0.03% / 0,03% | 1,000× / 1.000× | 100.00 s / 100,00 s |
| 40 dB / 40 dB | 0.00% / 0,00% | 0.00% / 0,00% | 0.00% / 0,00% | 0.00% / 0,00% | 10,000× / 10.000× | 1,000.00 s / 1.000,00 s |

Reading: outdoor coverage does not walk indoors — from an assumed outdoor mean of 10 usable transmitters (98.97% chance of at least four), an assumed 10 dB of building penetration at exponent 3.5 already leaves only about a 28% chance of keeping the four-transmitter minimum, and 20 dB shrinks the usable radius to about 268 m of an assumed 1 km, the mean count to 0.72 and the chance of four to 0.63%; buying 20 dB back costs 100× power or 100× integration time (an assumed 0.1 s fix becomes 10 s), and the surviving paths are disproportionately reflected. Consequences for the plan: indoor strata are measured and published separately per building class, floor and depth — penetration loss, mean usable transmitters and P(at least four), not an outdoor coverage circle — critical indoor sites get indoor anchors or another declared layer, and no urban coverage claim is valid without stating where inside the building it holds.

Leitura: cobertura externa não entra no edifício — de uma média externa assumida de 10 transmissores utilizáveis (98,97% de chance de pelo menos quatro), 10 dB assumidos de penetração a expoente 3,5 já deixam só cerca de 28% de chance de manter o mínimo de quatro transmissores, e 20 dB encolhem o raio utilizável para cerca de 268 m de 1 km assumido, a contagem média para 0,72 e a chance de quatro para 0,63%; comprar 20 dB de volta custa 100× em potência ou 100× em tempo de integração (posição assumida de 0,1 s vira 10 s), e os trajetos sobreviventes são desproporcionalmente refletidos. Consequências para o plano: estratos internos são medidos e publicados separadamente por classe de edifício, andar e profundidade — perda de penetração, média de transmissores utilizáveis e P(pelo menos quatro), não um círculo de cobertura externa —, sítios internos críticos recebem âncoras internas ou outra camada declarada, e nenhuma afirmação de cobertura urbana vale sem dizer onde dentro do edifício ela se sustenta.

## Timestamp quantization / Quantização do carimbo de tempo

Exact uniform-quantization arithmetic, not a measurement of any handset, transmitter or clock. A timestamp recorded in steps of q carries a uniform error on [−q/2, q/2] with sigma q/√12; in a one-way pseudorange that is c·q/√12 metres of range sigma before any radio noise, multipath or synchronisation error, with a peak of c·q/2. A two-way (round-trip) range differences two such timestamps and halves, giving c·q/√24. Steps are stated assumptions. Averaging N readings divides sigma by √N only if the quantization phases are independent; a clock phase-locked to the measurement epoch repeats the same rounding every time and averaging buys nothing, so the averaged columns are an independence assumption, not a promise.

Aritmética exata de quantização uniforme, não medição de aparelho, transmissor ou relógio. Um carimbo registrado em passos de q carrega erro uniforme em [−q/2, q/2] com sigma q/√12; numa pseudodistância de ida isso é c·q/√12 metros de sigma de distância antes de qualquer ruído de rádio, multipercurso ou erro de sincronização, com pico de c·q/2. Uma distância de ida e volta diferencia dois carimbos assim e divide por dois, dando c·q/√24. Os passos são premissas declaradas. Tirar média de N leituras divide o sigma por √N só se as fases de quantização forem independentes; relógio travado em fase com a época de medição repete o mesmo arredondamento sempre e a média não compra nada, logo as colunas de média são uma premissa de independência, não promessa.

| Assumed timestamp step / Passo assumido do carimbo | One-way range sigma / Sigma de distância de ida | One-way peak / Pico de ida | Two-way range sigma / Sigma de distância de ida e volta | Sigma averaged over 100, independent phases / Sigma com média de 100, fases independentes |
|---:|---:|---:|---:|---:|
| 1 ns / 1 ns | 0.087 m / 0,087 m | 0.15 m / 0,15 m | 0.061 m / 0,061 m | 0.009 m / 0,009 m |
| 10 ns / 10 ns | 0.865 m / 0,865 m | 1.50 m / 1,50 m | 0.612 m / 0,612 m | 0.087 m / 0,087 m |
| 33 ns / 33 ns | 2.856 m / 2,856 m | 4.95 m / 4,95 m | 2.019 m / 2,019 m | 0.286 m / 0,286 m |
| 100 ns / 100 ns | 8.654 m / 8,654 m | 14.99 m / 14,99 m | 6.119 m / 6,119 m | 0.865 m / 0,865 m |
| 1,000 ns / 1.000 ns | 86.543 m / 86,543 m | 149.90 m / 149,90 m | 61.195 m / 61,195 m | 8.654 m / 8,654 m |

| Sigma allocation for this term / Alocação de sigma para este termo | Max one-way step / Passo máximo de ida | Max two-way step / Passo máximo de ida e volta |
|---:|---:|---:|
| 1 m / 1 m | 11.55 ns / 11,55 ns | 16.34 ns / 16,34 ns |
| 3 m / 3 m | 34.66 ns / 34,66 ns | 49.02 ns / 49,02 ns |
| 10 m / 10 m | 115.55 ns / 115,55 ns | 163.41 ns / 163,41 ns |

Reading: the timestamp step is an error floor no estimator can go below — an assumed 1 µs step imposes about 86.5 m of one-way range sigma (61.2 m two-way) before the radio contributes anything, an assumed 100 ns step already spends 8.65 m, and holding this term to a 3 m sigma allocation requires a step of at most about 34.7 ns one-way. Averaging rescues a coarse step only under independent quantization phases, which a phase-locked clock does not provide. Consequences for the plan: every measurement interface declares its actual timestamp step, where in the chain the stamp is taken and whether sub-step interpolation is applied; pilot strata measure the quantization residual per handset class rather than trusting the nominal stamp; and no accuracy claim below the timestamp floor of the interfaces involved is valid.

Leitura: o passo do carimbo é um piso de erro abaixo do qual nenhum estimador desce — um passo assumido de 1 µs impõe cerca de 86,5 m de sigma de distância de ida (61,2 m em ida e volta) antes de o rádio contribuir com qualquer coisa, um passo assumido de 100 ns já gasta 8,65 m, e segurar este termo numa alocação de 3 m de sigma exige passo de no máximo cerca de 34,7 ns em ida. Média resgata passo grosso só sob fases de quantização independentes, que um relógio travado em fase não fornece. Consequências para o plano: cada interface de medição declara o passo real do carimbo, onde na cadeia ele é tomado e se há interpolação abaixo do passo; os estratos do piloto medem o resíduo de quantização por classe de aparelho em vez de confiar no carimbo nominal; e nenhuma afirmação de precisão abaixo do piso de carimbo das interfaces envolvidas é válida.

## Air refractivity / Refratividade do ar

Exact scaling arithmetic, not a measurement of any path, band or climate. Air has refractive index n = 1 + N·10⁻⁶ with N of a few hundred (assumed 300 here), so a range computed with the vacuum speed of light is too long by N·10⁻⁶ × range — about 0.3 m per kilometre at the assumed N. Correcting with a standard or assumed N leaves the residual ΔN × range; the dry-air term N_dry = 77.6·P/T (P in hPa, T in K) at the assumed 1,013 hPa and 288 K is about 272.9 ppm, and humidity adds a further term not modelled here. These are per-range biases before the estimator: a part common to all ranges can be absorbed by a receiver clock-bias term, so what reaches the position is chiefly the differential part across transmitters at different ranges and through different air; two-way ranging does not cancel it, because both directions slow by the same fraction. For the low-frequency groundwave layer the analogous propagation correction is the ASF term treated separately — this section is the air-path term for the mobile and other line-of-sight layers, and a reminder that no layer may silently use vacuum c.

Aritmética exata de escala, não medição de trajeto, faixa ou clima. O ar tem índice de refração n = 1 + N·10⁻⁶ com N de algumas centenas (assumido 300 aqui), logo uma distância calculada com a velocidade da luz no vácuo fica longa demais por N·10⁻⁶ × distância — cerca de 0,3 m por quilômetro no N assumido. Corrigir com um N padrão ou assumido deixa o resíduo ΔN × distância; o termo de ar seco N_seco = 77,6·P/T (P em hPa, T em K) nos assumidos 1.013 hPa e 288 K é cerca de 272,9 ppm, e a umidade soma um termo adicional não modelado aqui. São vieses por distância antes do estimador: a parte comum a todas as distâncias pode ser absorvida por um termo de viés de relógio do receptor, logo o que chega à posição é principalmente a parte diferencial entre transmissores a distâncias diferentes e por ares diferentes; ida e volta não cancela, porque os dois sentidos atrasam na mesma fração. Para a camada de onda de solo de baixa frequência, a correção de propagação análoga é o termo ASF tratado separadamente — esta seção é o termo do trajeto no ar para a camada móvel e outras camadas em linha de visada, e um lembrete de que nenhuma camada pode usar c do vácuo em silêncio.

| Assumed range / Distância assumida | Uncorrected bias at assumed N=300 ppm / Viés sem correção no N assumido de 300 ppm | Residual, ΔN=5 ppm / Resíduo, ΔN=5 ppm | ΔN=10 ppm / ΔN=10 ppm | ΔN=30 ppm / ΔN=30 ppm | ΔN=50 ppm / ΔN=50 ppm |
|---:|---:|---:|---:|---:|---:|
| 1 km / 1 km | 0.300 / 0,300 m | 0.005 / 0,005 m | 0.010 / 0,010 m | 0.030 / 0,030 m | 0.050 / 0,050 m |
| 3 km / 3 km | 0.900 / 0,900 m | 0.015 / 0,015 m | 0.030 / 0,030 m | 0.090 / 0,090 m | 0.150 / 0,150 m |
| 10 km / 10 km | 3.000 / 3,000 m | 0.050 / 0,050 m | 0.100 / 0,100 m | 0.300 / 0,300 m | 0.500 / 0,500 m |
| 30 km / 30 km | 9.000 / 9,000 m | 0.150 / 0,150 m | 0.300 / 0,300 m | 0.900 / 0,900 m | 1.500 / 1,500 m |
| 100 km / 100 km | 30.000 / 30,000 m | 0.500 / 0,500 m | 1.000 / 1,000 m | 3.000 / 3,000 m | 5.000 / 5,000 m |
| 300 km / 300 km | 90.000 / 90,000 m | 1.500 / 1,500 m | 3.000 / 3,000 m | 9.000 / 9,000 m | 15.000 / 15,000 m |
| 1,000 km / 1.000 km | 300.000 / 300,000 m | 5.000 / 5,000 m | 10.000 / 10,000 m | 30.000 / 30,000 m | 50.000 / 50,000 m |

| Range budget for this term / Orçamento de distância para este termo | Max range uncorrected / Distância máxima sem correção | ΔN=5 ppm / ΔN=5 ppm | ΔN=10 ppm / ΔN=10 ppm | ΔN=30 ppm / ΔN=30 ppm | ΔN=50 ppm / ΔN=50 ppm |
|---:|---:|---:|---:|---:|---:|
| 1 / 1 m | 3.33 / 3,33 km | 200.00 / 200,00 km | 100.00 / 100,00 km | 33.33 / 33,33 km | 20.00 / 20,00 km |
| 3 / 3 m | 10.00 / 10,00 km | 600.00 / 600,00 km | 300.00 / 300,00 km | 100.00 / 100,00 km | 60.00 / 60,00 km |
| 10 / 10 m | 33.33 / 33,33 km | 2,000.00 / 2.000,00 km | 1,000.00 / 1.000,00 km | 333.33 / 333,33 km | 200.00 / 200,00 km |

Weather sensitivity at the assumed state (dry term only): +10 hPa raises N by about 2.69 ppm and +10 K lowers it by about 9.48 ppm, before any humidity change — so an assumed residual of 10–30 ppm between the correction model and the actual air along the path is a weather-sized quantity, not a rounding error.

Sensibilidade ao tempo no estado assumido (só termo seco): +10 hPa elevam N em cerca de 2,69 ppm e +10 K o reduzem em cerca de 9,48 ppm, antes de qualquer mudança de umidade — logo um resíduo assumido de 10–30 ppm entre o modelo de correção e o ar real ao longo do trajeto é uma quantidade do tamanho do tempo, não erro de arredondamento.

Reading: vacuum c is a bias, not a constant of the system — at the assumed N=300 ppm an uncorrected 10 km range is already about 3 m too long and a 100 km range about 30 m, the whole urban budget, while the short ranges of a dense mobile layer (1–3 km assumed) keep the uncorrected term at about 0.3–0.9 m. A standard correction moves the problem to the residual: an assumed ΔN of 30 ppm still leaves about 3 m at 100 km and 30 m at 1,000 km, and holding this term to a 3 m budget allows only about 10 km uncorrected or about 100 km at ΔN=30 ppm. The common part across similar ranges can hide in the clock-bias term, which is exactly why it must be budgeted differentially rather than declared absorbed. Consequences for the plan: every layer declares its propagation-speed model (assumed refractivity or ASF equivalent, meteorological inputs and their age, correction applied per range), pilot strata publish the residual refractivity error against reference receivers at known points across seasons and weather, and no range or accuracy claim is valid for a layer that cannot state which speed of light it used.

Leitura: c do vácuo é um viés, não uma constante do sistema — no N assumido de 300 ppm, uma distância de 10 km sem correção já fica cerca de 3 m longa demais e uma de 100 km cerca de 30 m, todo o orçamento urbano, enquanto as distâncias curtas de uma camada móvel densa (1–3 km assumidos) mantêm o termo sem correção em cerca de 0,3–0,9 m. Uma correção padrão transfere o problema para o resíduo: um ΔN assumido de 30 ppm ainda deixa cerca de 3 m a 100 km e 30 m a 1.000 km, e segurar este termo num orçamento de 3 m permite só cerca de 10 km sem correção ou cerca de 100 km a ΔN=30 ppm. A parte comum entre distâncias parecidas pode se esconder no termo de viés de relógio, e é exatamente por isso que ele precisa ser orçado diferencialmente em vez de declarado absorvido. Consequências para o plano: cada camada declara seu modelo de velocidade de propagação (refratividade assumida ou equivalente ASF, entradas meteorológicas e sua idade, correção aplicada por distância), os estratos do piloto publicam o erro residual de refratividade contra receptores de referência em pontos conhecidos ao longo de estações e tempos, e nenhuma afirmação de distância ou precisão vale para uma camada que não sabe dizer qual velocidade da luz usou.

## Earth rotation (Sagnac term) / Rotação da Terra (termo de Sagnac)

Exact first-order arithmetic, not a measurement of any path or receiver. Transmitter and receiver both rotate with the Earth, but the signal needs range/c seconds in flight (about 3.34 ms over an assumed 1,000 km) and the endpoints move during that time. A solver that uses transmitter and receiver coordinates at the same epoch, instead of emission versus reception epoch in a rotating frame, misses a term of order v_rot·range/c, where v_rot is the surface rotation speed at the latitude (ω·R_eq·cos(latitude), about 465 m/s at the equator). Only the east-west component of the path projects at first order, so the tables are the maximum (pure east-west path) at an assumed latitude of −15° (v_rot about 449 m/s); a north-south path has about zero first-order term, and opposite-direction paths carry opposite signs, so the differential across transmitters can reach twice the single-path value while any common part hides in the receiver clock bias.

Aritmética exata de primeira ordem, não medição de trajeto ou receptor. Transmissor e receptor giram com a Terra, mas o sinal precisa de distância/c segundos em voo (cerca de 3,34 ms em 1.000 km assumidos) e os extremos se movem nesse intervalo. Um resolvedor que usa coordenadas de transmissor e receptor na mesma época, em vez de época de emissão versus recepção num referencial girante, perde um termo da ordem de v_rot·distância/c, onde v_rot é a velocidade de rotação da superfície na latitude (ω·R_eq·cos(latitude), cerca de 465 m/s no equador). Só a componente leste-oeste do trajeto projeta em primeira ordem, logo as tabelas são o máximo (trajeto puramente leste-oeste) na latitude assumida de −15° (v_rot cerca de 449 m/s); trajeto norte-sul tem termo de primeira ordem cerca de zero, e trajetos de sentidos opostos carregam sinais opostos, logo o diferencial entre transmissores pode chegar ao dobro do valor de um trajeto enquanto a parte comum se esconde no viés de relógio do receptor.

| Assumed range / Distância assumida | Max Sagnac range term at assumed −15° / Termo máximo de Sagnac a −15° assumidos | Time equivalent / Equivalente em tempo | Propagation time / Tempo de propagação |
|---:|---:|---:|---:|
| 1 km / 1 km | 0.0015 / 0,0015 m | 0.005 / 0,005 ns | 0.0033 / 0,0033 ms |
| 3 km / 3 km | 0.0045 / 0,0045 m | 0.015 / 0,015 ns | 0.0100 / 0,0100 ms |
| 10 km / 10 km | 0.0150 / 0,0150 m | 0.050 / 0,050 ns | 0.0334 / 0,0334 ms |
| 30 km / 30 km | 0.0450 / 0,0450 m | 0.150 / 0,150 ns | 0.1001 / 0,1001 ms |
| 100 km / 100 km | 0.1499 / 0,1499 m | 0.500 / 0,500 ns | 0.3336 / 0,3336 ms |
| 300 km / 300 km | 0.4496 / 0,4496 m | 1.500 / 1,500 ns | 1.0007 / 1,0007 ms |
| 1,000 km / 1.000 km | 1.4985 / 1,4985 m | 4.999 / 4,999 ns | 3.3356 / 3,3356 ms |
| 2,000 km / 2.000 km | 2.9971 / 2,9971 m | 9.997 / 9,997 ns | 6.6713 / 6,6713 ms |

| Assumed latitude / Latitude assumida | Surface rotation speed / Velocidade de rotação da superfície | Max term at assumed 1,000 km / Termo máximo a 1.000 km assumidos |
|---:|---:|---:|
| 0° / 0° | 465.10 / 465,10 m/s | 1.551 / 1,551 m |
| −5° / −5° | 463.33 / 463,33 m/s | 1.546 / 1,546 m |
| −15° / −15° | 449.25 / 449,25 m/s | 1.499 / 1,499 m |
| −25° / −25° | 421.52 / 421,52 m/s | 1.406 / 1,406 m |
| −33° / −33° | 390.07 / 390,07 m/s | 1.301 / 1,301 m |

| Range budget for this term / Orçamento de distância para este termo | Max east-west range uncorrected at assumed −15° / Distância leste-oeste máxima sem correção a −15° assumidos |
|---:|---:|
| 0.1 / 0,1 m | 66.73 / 66,73 km |
| 0.3 / 0,3 m | 200.19 / 200,19 km |
| 1 / 1 m | 667.31 / 667,31 km |
| 3 / 3 m | 2,001.94 / 2.001,94 km |

Reading: the term is honestly small where the mobile layer lives — about 1.5 mm/km at the assumed −15°, so millimetres at dense-mobile ranges — and honestly material where the long-range layer and nanosecond timing live: about 1.50 m (5.0 ns) at an assumed 1,000 km east-west, about 3.0 m at 2,000 km, and up to about 3.0 m of differential between opposite-direction 1,000 km paths, which no clock-bias term absorbs. Brazil's low latitudes sit near the maximum of the cosine, so a solver imported from high-latitude tuning carries its smallest case into the country where the term is near its largest; and because the sign flips with path direction, the omission does not look like a constant bias in residuals — it looks like geometry-dependent noise that east-west test routes expose and north-south routes hide. Consequences for the plan: every solver declares its rotating-frame/emission-epoch convention, pilot test vectors include east-west, west-east and north-south long-range geometries with the correction on and off, and no long-range accuracy or timing claim is valid from a solver that cannot state its epoch convention.

Leitura: o termo é honestamente pequeno onde a camada móvel vive — cerca de 1,5 mm/km nos −15° assumidos, logo milímetros nas distâncias móveis densas — e honestamente material onde vivem a camada de longo alcance e o tempo em nanossegundos: cerca de 1,50 m (5,0 ns) a 1.000 km leste-oeste assumidos, cerca de 3,0 m a 2.000 km, e até cerca de 3,0 m de diferencial entre trajetos opostos de 1.000 km, que nenhum termo de viés de relógio absorve. As baixas latitudes do Brasil ficam perto do máximo do cosseno, logo um resolvedor importado de ajuste em latitude alta traz seu caso menor para o país onde o termo é quase o maior; e como o sinal inverte com o sentido do trajeto, a omissão não parece viés constante nos resíduos — parece ruído dependente de geometria que rotas de teste leste-oeste expõem e rotas norte-sul escondem. Consequências para o plano: cada resolvedor declara sua convenção de referencial girante/época de emissão, os vetores de teste do piloto incluem geometrias de longo alcance leste-oeste, oeste-leste e norte-sul com a correção ligada e desligada, e nenhuma afirmação de precisão ou de tempo em longo alcance vale de um resolvedor que não sabe dizer sua convenção de época.

## Earth curvature: arc, chord and tangent plane / Curvatura da Terra: arco, corda e plano tangente

Exact spherical geometry, not a measurement. A line-of-sight radio range is the straight chord between endpoints, a groundwave delay follows approximately the surface arc, and a flat local tangent-plane solver places a distant transmitter at the receiver's height instead of below the tangent plane. With an assumed spherical Earth radius of 6,371 km, arc minus chord is d − 2R·sin(d/2R), the tangent-plane drop is R·(1 − cos(d/R)) and the depression angle of a distant transmitter below the local horizontal is d/2R. Ellipticity, terrain and antenna heights are ignored; distances and radius are stated assumptions for sensitivity.

Geometria esférica exata, não medição. Distância de rádio em visada direta é a corda reta entre os extremos, atraso de onda de solo segue aproximadamente o arco da superfície, e resolvedor em plano tangente local plano coloca transmissor distante na altura do receptor em vez de abaixo do plano tangente. Com raio terrestre esférico assumido de 6.371 km, arco menos corda é d − 2R·sin(d/2R), a queda abaixo do plano tangente é R·(1 − cos(d/R)) e o ângulo de depressão de um transmissor distante abaixo da horizontal local é d/2R. Elipticidade, terreno e alturas de antena são ignorados; distâncias e raio são premissas declaradas para sensibilidade.

| Assumed surface distance / Distância de superfície assumida | Arc minus chord / Arco menos corda | Tangent-plane drop / Queda abaixo do plano tangente | Depression angle / Ângulo de depressão |
|---:|---:|---:|---:|
| 1 km / 1 km | 0.0000 / 0,0000 m | 0.08 / 0,08 m | 0.0045 / 0,0045° |
| 3 km / 3 km | 0.0000 / 0,0000 m | 0.71 / 0,71 m | 0.0135 / 0,0135° |
| 10 km / 10 km | 0.0010 / 0,0010 m | 7.85 / 7,85 m | 0.0450 / 0,0450° |
| 30 km / 30 km | 0.0277 / 0,0277 m | 70.63 / 70,63 m | 0.1349 / 0,1349° |
| 100 km / 100 km | 1.0265 / 1,0265 m | 784.79 / 784,79 m | 0.4497 / 0,4497° |
| 300 km / 300 km | 27.7157 / 27,7157 m | 7,061.95 / 7.061,95 m | 1.3490 / 1,3490° |
| 1,000 km / 1.000 km | 1,026.22 / 1.026,22 m | 78,319.62 / 78.319,62 m | 4.4966 / 4,4966° |
| 2,000 km / 2.000 km | 8,202.17 / 8.202,17 m | 311,352.90 / 311.352,90 m | 8.9932 / 8,9932° |

| Range budget for this term / Orçamento de distância para este termo | Max surface distance, arc/chord confusion / Distância máxima de superfície, confusão arco/corda | Max surface distance, flat tangent plane / Distância máxima de superfície, plano tangente plano |
|---:|---:|---:|
| 0.1 / 0,1 m | 46.01 / 46,01 km | 1.13 / 1,13 km |
| 1 / 1 m | 99.13 / 99,13 km | 3.57 / 3,57 km |
| 10 / 10 m | 213.57 / 213,57 km | 11.29 / 11,29 km |

Reading: the two curvature terms punish different shortcuts. Arc-versus-chord confusion grows with the cube of distance, so it is honestly negligible where the dense mobile layer lives (about 1 mm at an assumed 10 km) and honestly kilometre-scale where the long-range layer lives (about 1.03 m at 100 km, about 27.7 m at 300 km, about 1,026 m at 1,000 km) — and the two layers need opposite conventions, chord for line-of-sight ranges and approximately arc for groundwave delay, so a shared solver that silently picks one is wrong for the other layer by exactly this table. The tangent-plane drop grows with the square and bites much earlier: a distant transmitter assumed at receiver height is already about 7.85 m wrong at an assumed 10 km and about 785 m wrong at 100 km, which corrupts any height constraint, elevation-dependent weighting or vertical geometry long before the chord matters; a 1 m budget allows about 99 km of arc/chord confusion but only about 3.6 km of flat plane. Consequences for the plan: every layer declares whether its modelled range is chord, arc or another convention, assistance coordinates are three-dimensional in a declared frame rather than map distances, flat solvers declare a radius of validity, and pilot test vectors include 100 km and 1,000 km geometries with the convention on and off.

Leitura: os dois termos de curvatura punem atalhos diferentes. A confusão arco versus corda cresce com o cubo da distância, logo é honestamente desprezível onde vive a camada móvel densa (cerca de 1 mm a 10 km assumidos) e honestamente quilométrica onde vive a camada de longo alcance (cerca de 1,03 m a 100 km, cerca de 27,7 m a 300 km, cerca de 1.026 m a 1.000 km) — e as duas camadas precisam de convenções opostas, corda para distâncias em visada direta e aproximadamente arco para atraso de onda de solo, logo um resolvedor compartilhado que escolhe uma em silêncio erra para a outra camada exatamente por esta tabela. A queda abaixo do plano tangente cresce com o quadrado e morde muito antes: transmissor distante assumido na altura do receptor já erra cerca de 7,85 m a 10 km assumidos e cerca de 785 m a 100 km, o que corrompe qualquer restrição de altura, ponderação dependente de elevação ou geometria vertical muito antes de a corda importar; um orçamento de 1 m permite cerca de 99 km de confusão arco/corda, mas só cerca de 3,6 km de plano plano. Consequências para o plano: cada camada declara se sua distância modelada é corda, arco ou outra convenção, coordenadas de assistência são tridimensionais num referencial declarado em vez de distâncias de mapa, resolvedores planos declaram raio de validade, e os vetores de teste do piloto incluem geometrias de 100 km e 1.000 km com a convenção ligada e desligada.

## Fresnel clearance: line of sight is not enough / Folga de Fresnel: visada livre não basta

Exact midpoint geometry, not a measurement. The first Fresnel radius at the midpoint of a path of length D and wavelength λ is 0.5·√(λ·D); the Earth bulge at the midpoint under an assumed refraction factor k = 4/3 and assumed Earth radius of 6,371 km is D²/(8·k·R). The required tower height keeps an assumed 60% of the Fresnel radius clear above flat, obstacle-free ground with the receiver at an assumed 1.5 m: tower = 2·(bulge + 0.6·radius) − 1.5 m. The 60% fraction is an assumed design criterion for the pilot to validate, not a physical law; frequencies, distances and heights are stated sensitivity assumptions, and real usable range needs measured path profiles per terrain class.

Geometria exata no ponto médio, não medição. O raio da primeira zona de Fresnel no meio de um trajeto de comprimento D e comprimento de onda λ é 0,5·√(λ·D); o bojo da Terra no ponto médio, com fator de refração assumido k = 4/3 e raio terrestre assumido de 6.371 km, é D²/(8·k·R). A altura de torre exigida mantém 60% assumidos do raio de Fresnel livres sobre terreno plano sem obstáculo, com receptor a 1,5 m assumidos: torre = 2·(bojo + 0,6·raio) − 1,5 m. A fração de 60% é critério de projeto assumido, a validar no piloto, não lei física; frequências, distâncias e alturas são premissas declaradas de sensibilidade, e o raio utilizável real exige perfil de trajeto medido por classe de terreno.

| Assumed frequency / Frequência assumida | Assumed distance / Distância assumida | First Fresnel radius, midpoint / Raio da primeira zona de Fresnel, ponto médio | Earth bulge, midpoint / Bojo da Terra, ponto médio | Required tower height / Altura de torre exigida |
|---:|---:|---:|---:|---:|
| 700 MHz | 1 km | 10.35 / 10,35 m | 0.01 / 0,01 m | 10.95 / 10,95 m |
| 700 MHz | 3 km | 17.92 / 17,92 m | 0.13 / 0,13 m | 20.27 / 20,27 m |
| 700 MHz | 10 km | 32.72 / 32,72 m | 1.47 / 1,47 m | 40.71 / 40,71 m |
| 700 MHz | 20 km | 46.27 / 46,27 m | 5.89 / 5,89 m | 65.80 / 65,80 m |
| 900 MHz | 1 km | 9.13 / 9,13 m | 0.01 / 0,01 m | 9.48 / 9,48 m |
| 900 MHz | 3 km | 15.81 / 15,81 m | 0.13 / 0,13 m | 17.73 / 17,73 m |
| 900 MHz | 10 km | 28.86 / 28,86 m | 1.47 / 1,47 m | 36.07 / 36,07 m |
| 900 MHz | 20 km | 40.81 / 40,81 m | 5.89 / 5,89 m | 59.24 / 59,24 m |
| 1800 MHz | 1 km | 6.45 / 6,45 m | 0.01 / 0,01 m | 6.27 / 6,27 m |
| 1800 MHz | 3 km | 11.18 / 11,18 m | 0.13 / 0,13 m | 12.18 / 12,18 m |
| 1800 MHz | 10 km | 20.41 / 20,41 m | 1.47 / 1,47 m | 25.93 / 25,93 m |
| 1800 MHz | 20 km | 28.86 / 28,86 m | 5.89 / 5,89 m | 44.90 / 44,90 m |
| 3500 MHz | 1 km | 4.63 / 4,63 m | 0.01 / 0,01 m | 4.08 / 4,08 m |
| 3500 MHz | 3 km | 8.02 / 8,02 m | 0.13 / 0,13 m | 8.38 / 8,38 m |
| 3500 MHz | 10 km | 14.63 / 14,63 m | 1.47 / 1,47 m | 19.00 / 19,00 m |
| 3500 MHz | 20 km | 20.69 / 20,69 m | 5.89 / 5,89 m | 35.11 / 35,11 m |

Reading: the clearance bill is paid in tower height, and it is not small. At an assumed 900 MHz the Fresnel radius alone is about 28.9 m at 10 km and 40.8 m at 20 km — wider than the midpoint height of the line from an assumed 30 m tower to a handset — so 60% clearance over flat, obstacle-free ground already requires about a 36.1 m tower at 10 km and 59.2 m at 20 km, before any tree, building or hill is added, and each metre of midpoint obstacle costs two metres of tower. Lower frequency is not a free rural answer: at an assumed 700 MHz/10 km the required height rises to about 40.7 m, while at 3,500 MHz/10 km it falls to about 19.0 m, without higher frequency thereby promising the same reach. Consequences for the plan: mobile-layer spacing and site counts state frequency, clearance fraction, measured terrain profile and real existing tower heights; a usable radius derived from the radio horizon alone overstates coverage, and pilot path surveys record clearance fraction alongside received power so the 60% criterion is validated or replaced with evidence.

Leitura: a conta da folga é paga em altura de torre, e não é pequena. A 900 MHz assumidos o raio de Fresnel sozinho é de cerca de 28,9 m a 10 km e 40,8 m a 20 km — mais largo que a altura no ponto médio da linha de uma torre assumida de 30 m até o aparelho —, logo folga de 60% sobre terreno plano sem obstáculo já exige torre de cerca de 36,1 m a 10 km e 59,2 m a 20 km, antes de qualquer árvore, prédio ou morro, e cada metro de obstáculo no ponto médio custa dois metros de torre. Frequência menor não é resposta rural gratuita: a 700 MHz/10 km assumidos a altura exigida sobe para cerca de 40,7 m, enquanto a 3.500 MHz/10 km cai para cerca de 19,0 m, sem que frequência maior prometa por isso o mesmo alcance. Consequências para o plano: espaçamento e contagem de sítios da camada móvel declaram frequência, fração de folga, perfil de terreno medido e altura real das torres existentes; raio utilizável derivado só do horizonte de rádio superestima cobertura, e o levantamento de trajetos do piloto registra fração de folga junto com potência recebida para validar ou substituir o critério de 60% com evidência.

## Motion during integration: a fix is a window, not an instant / Movimento durante a integração: a posição é uma janela, não um instante

Exact arithmetic, not a measurement. Integrating for T seconds at speed v averages the measurement over a travel span of v·T metres; timestamping that average at the window end instead of its midpoint offsets it by v·T/2 along the direction of travel. An assumed smear budget B caps integration at B/v. Motion also Doppler-shifts the carrier by at most f·v/c for radial motion. Speeds, integration times, frequencies and budgets below are stated sensitivity assumptions.

Aritmética exata, não medição. Integrar por T segundos à velocidade v média a medição sobre um trecho percorrido de v·T metros; carimbar essa média no fim da janela em vez do meio a desloca de v·T/2 no sentido do movimento. Orçamento de borrão assumido B limita a integração a B/v. O movimento também desloca a portadora por Doppler de até f·v/c em movimento radial. Velocidades, tempos de integração, frequências e orçamentos abaixo são premissas declaradas de sensibilidade.

| Assumed speed / Velocidade assumida | Span at 0.01 s / Trecho a 0,01 s | Span at 0.1 s / Trecho a 0,1 s | Span at 1 s / Trecho a 1 s | Span at 10 s / Trecho a 10 s | End-timestamp offset at 1 s / Deslocamento de carimbo no fim a 1 s | Max integration, 3 m budget / Integração máxima, orçamento de 3 m |
|---:|---:|---:|---:|---:|---:|---:|
| 5 km/h | 0.01 / 0,01 m | 0.14 / 0,14 m | 1.39 / 1,39 m | 13.89 / 13,89 m | 0.69 / 0,69 m | 2.16 / 2,16 s |
| 30 km/h | 0.08 / 0,08 m | 0.83 / 0,83 m | 8.33 / 8,33 m | 83.33 / 83,33 m | 4.17 / 4,17 m | 0.36 / 0,36 s |
| 60 km/h | 0.17 / 0,17 m | 1.67 / 1,67 m | 16.67 / 16,67 m | 166.67 / 166,67 m | 8.33 / 8,33 m | 0.18 / 0,18 s |
| 100 km/h | 0.28 / 0,28 m | 2.78 / 2,78 m | 27.78 / 27,78 m | 277.78 / 277,78 m | 13.89 / 13,89 m | 0.108 / 0,108 s |

| Assumed frequency / Frequência assumida | Max Doppler at 5 km/h / Doppler máximo a 5 km/h | At 30 km/h / A 30 km/h | At 60 km/h / A 60 km/h | At 100 km/h / A 100 km/h | Uncompensated cycles in 0.1 s at 100 km/h / Ciclos não compensados em 0,1 s a 100 km/h |
|---:|---:|---:|---:|---:|---:|
| 0.1 / 0,1 MHz | 0.0005 / 0,0005 Hz | 0.0028 / 0,0028 Hz | 0.0056 / 0,0056 Hz | 0.0093 / 0,0093 Hz | 0.0009 / 0,0009 |
| 700 MHz | 3.24 / 3,24 Hz | 19.46 / 19,46 Hz | 38.92 / 38,92 Hz | 64.86 / 64,86 Hz | 6.49 / 6,49 |
| 900 MHz | 4.17 / 4,17 Hz | 25.02 / 25,02 Hz | 50.03 / 50,03 Hz | 83.39 / 83,39 Hz | 8.34 / 8,34 |
| 3,500 / 3.500 MHz | 16.21 / 16,21 Hz | 97.29 / 97,29 Hz | 194.58 / 194,58 Hz | 324.30 / 324,30 Hz | 32.43 / 32,43 |

Reading: averaging is not free while moving. At an assumed 100 km/h a 1 s integration already spans about 27.8 m — nearly the whole urban target — and the assumed 10 s integration that buys back indoor penetration loss spans about 277.8 m, so that fix is a route segment, not a point; timestamping it at the window end adds a systematic half-span offset (about 13.9 m at 100 km/h / 1 s) in the direction of travel. An assumed 3 m smear budget allows about 2.16 s of integration at walking speed but only about 0.11 s at 100 km/h, and uncompensated Doppler at an assumed 900 MHz / 100 km/h accumulates about 8.3 carrier cycles in 0.1 s, so coherent integration at vehicle speed requires Doppler compensation or non-coherent combining, while the assumed 0.1 MHz long-wave layer barely notices the same motion (about 0.009 Hz). Consequences for the plan: each layer declares maximum integration time per speed class and midpoint timestamping, Doppler handling is a declared design choice, and pilot accuracy is reported per speed class with integration time stated — a static or pedestrian result does not license a vehicle claim.

Leitura: média não é gratuita em movimento. A 100 km/h assumidos, integração de 1 s já cobre cerca de 27,8 m — quase toda a meta urbana — e a integração assumida de 10 s que compra de volta a perda de penetração em interiores cobre cerca de 277,8 m, logo essa posição é um trecho de rota, não um ponto; carimbá-la no fim da janela soma deslocamento sistemático de meio trecho (cerca de 13,9 m a 100 km/h/1 s) no sentido do movimento. Orçamento de borrão assumido de 3 m permite cerca de 2,16 s de integração a pé, mas só cerca de 0,11 s a 100 km/h, e o Doppler não compensado a 900 MHz/100 km/h assumidos acumula cerca de 8,3 ciclos de portadora em 0,1 s, logo integração coerente em velocidade de veículo exige compensação de Doppler ou combinação não coerente, enquanto a camada assumida de onda longa a 0,1 MHz mal percebe o mesmo movimento (cerca de 0,009 Hz). Consequências para o plano: cada camada declara tempo de integração máximo por classe de velocidade e carimbo no meio da janela, o tratamento de Doppler é escolha de projeto declarada, e a precisão do piloto é reportada por classe de velocidade com o tempo de integração declarado — resultado parado ou a pé não autoriza afirmação para veículo.

## Assistance coordinate precision: the file format spends the budget / Precisão das coordenadas de assistência: o formato do arquivo gasta o orçamento

Exact arithmetic, not a measurement. On an assumed spherical Earth of radius 6,371 km, one degree of latitude is about 111,194.93 m; rounding latitude to d decimal places quantizes it in steps of 10^-d degrees, with worst rounding half a step and rounding sigma step/√12. Longitude steps scale by cos(latitude). A binary32 float has 24 significand bits, so its spacing at magnitude m is 2^(floor(log2(m)) − 23). Radii, latitudes, budgets and magnitudes below are stated sensitivity assumptions.

Aritmética exata, não medição. Numa Terra esférica assumida de raio 6.371 km, um grau de latitude vale cerca de 111.194,93 m; arredondar a latitude a d casas decimais a quantiza em passos de 10^-d graus, com pior arredondamento de meio passo e sigma de arredondamento passo/√12. Passos de longitude escalam com cos(latitude). Um float binário de 32 bits tem 24 bits de significando, logo seu espaçamento à magnitude m é 2^(floor(log2(m)) − 23). Raios, latitudes, orçamentos e magnitudes abaixo são premissas declaradas de sensibilidade.

| Assumed decimal places / Casas decimais assumidas | Latitude step / Passo de latitude | Worst rounding / Pior arredondamento | Rounding sigma / Sigma de arredondamento | Longitude step at −15° / Passo de longitude a −15° | Longitude step at −33° / Passo de longitude a −33° |
|---:|---:|---:|---:|---:|---:|
| 3 | 111.1949 / 111,1949 m | 55.5975 / 55,5975 m | 32.0992 / 32,0992 m | 107.4061 / 107,4061 m | 93.2559 / 93,2559 m |
| 4 | 11.1195 / 11,1195 m | 5.5597 / 5,5597 m | 3.2099 / 3,2099 m | 10.7406 / 10,7406 m | 9.3256 / 9,3256 m |
| 5 | 1.1119 / 1,1119 m | 0.5560 / 0,5560 m | 0.3210 / 0,3210 m | 1.0741 / 1,0741 m | 0.9326 / 0,9326 m |
| 6 | 0.1112 / 0,1112 m | 0.0556 / 0,0556 m | 0.0321 / 0,0321 m | 0.1074 / 0,1074 m | 0.0933 / 0,0933 m |
| 7 | 0.0111 / 0,0111 m | 0.0056 / 0,0056 m | 0.0032 / 0,0032 m | 0.0107 / 0,0107 m | 0.0093 / 0,0093 m |
| 8 | 0.0011 / 0,0011 m | 0.0006 / 0,0006 m | 0.0003 / 0,0003 m | 0.0011 / 0,0011 m | 0.0009 / 0,0009 m |

| Assumed step budget / Orçamento de passo assumido | Minimum decimal places, latitude / Casas decimais mínimas, latitude |
|---:|---:|
| 10 / 10 m | 5 |
| 3 / 3 m | 5 |
| 1 / 1 m | 6 |
| 0.1 / 0,1 m | 7 |

| Assumed coordinate magnitude / Magnitude de coordenada assumida | Float32 spacing / Espaçamento float32 | Worst rounding / Pior arredondamento |
|---:|---:|---:|
| 6,371,000 / 6.371.000 m (Earth-centred / centrada na Terra) | 0.5 / 0,5 m | 0.25 / 0,25 m |
| 100,000 / 100.000 m | 0.0078125 / 0,0078125 m | 0.00390625 / 0,00390625 m |
| 10,000 / 10.000 m (local offset / deslocamento local) | 0.0009765625 / 0,0009765625 m | 0.00048828125 / 0,00048828125 m |
| 1,000 / 1.000 m | 0.00006103515625 / 0,00006103515625 m | 0.000030517578125 / 0,000030517578125 m |

Reading: the coordinate format is an error term with a sign and a size, chosen by whoever writes the assistance file. Four decimal places — tidy on a map — quantize every transmitter latitude in about 11.12 m steps, worst rounding about 5.56 m, before propagation, noise or geometry enter; five places leave about 1.11 m steps, and only six places bring the step to about 0.11 m. Longitude is never the binding axis at Brazilian latitudes because its step shrinks with cos(latitude) (about 1.07 m at an assumed −15° and 0.93 m at −33° for five places). The binary choice bites separately: a 32-bit float holding an Earth-centred coordinate spaces exactly 0.5 m, silently rounding every transmitter to a half-metre grid, while the same float holding a local offset from a declared origin is effectively exact at these budgets, and a signed 32-bit integer of millimetres spans about ±2,147 km — regional offsets yes, Earth-centred coordinates no. Consequences for the plan: the assistance protocol declares decimal places or integer unit, absolute versus local-offset coordinates with origin, frame and epoch, rounding rather than truncation (which doubles the worst error and biases it one way), and round-trip test vectors; a coordinate tolerance in the plan is meaningless until the format that carries it is specified.

Leitura: o formato da coordenada é um termo de erro com sinal e tamanho, escolhido por quem escreve o arquivo de assistência. Quatro casas decimais — bonitas no mapa — quantizam cada latitude de transmissor em passos de cerca de 11,12 m, pior arredondamento de cerca de 5,56 m, antes de propagação, ruído ou geometria entrarem; cinco casas deixam passos de cerca de 1,11 m, e só seis casas levam o passo a cerca de 0,11 m. A longitude nunca é o eixo que manda nas latitudes brasileiras, porque seu passo encolhe com cos(latitude) (cerca de 1,07 m a −15° assumidos e 0,93 m a −33° com cinco casas). A escolha binária morde separadamente: float de 32 bits guardando coordenada centrada na Terra espaça exatamente 0,5 m, arredondando em silêncio cada transmissor para uma grade de meio metro, enquanto o mesmo float guardando deslocamento local de uma origem declarada é efetivamente exato nestes orçamentos, e inteiro assinado de 32 bits em milímetros cobre cerca de ±2.147 km — deslocamentos regionais sim, coordenadas centradas na Terra não. Consequências para o plano: o protocolo de assistência declara casas decimais ou unidade inteira, coordenadas absolutas versus deslocamento local com origem, referencial e época, arredondamento em vez de truncamento (que dobra o pior erro e o enviesa num sentido só) e vetores de teste de ida e volta; tolerância de coordenada no plano não significa nada até o formato que a carrega estar especificado.

## Signal repetition ambiguity: ranges repeat every c·T / Ambiguidade de repetição do sinal: distâncias repetem a cada c·T

Exact arithmetic, not a measurement. A signal repeating every T seconds measures arrival time modulo T, so range is known only modulo c·T; picking the correct cycle needs coarse time better than T/2 (or a prior position better than c·T/2), and a wrong cycle jumps by the whole unambiguous range. For time-difference measurements the largest possible arrival-time difference is baseline/c, which sets the minimum period that avoids wrap. Periods, ranges and baselines below are stated sensitivity assumptions, not a claim about any deployed signal.

Aritmética exata, não medição. Sinal que se repete a cada T segundos mede chegada módulo T, logo distância só é conhecida módulo c·T; escolher o ciclo certo exige tempo grosseiro melhor que T/2 (ou posição prévia melhor que c·T/2), e ciclo errado salta o alcance não ambíguo inteiro. Em diferença de tempo, a maior diferença de chegada possível é linha de base/c, o que fixa o período mínimo sem volta. Períodos, alcances e linhas de base abaixo são premissas declaradas de sensibilidade, não afirmação sobre sinal implantado algum.

| Assumed repetition period / Período de repetição assumido | Unambiguous range c·T / Alcance não ambíguo c·T | Wrong-cycle jump / Salto de ciclo errado | Coarse time needed (< T/2) / Tempo grosseiro necessário (< T/2) | Coarse position needed / Posição grosseira necessária |
|---:|---:|---:|---:|---:|
| 0.01 / 0,01 ms | 2.9979 / 2,9979 km | 2.9979 / 2,9979 km | 0.005 / 0,005 ms | 1.4990 / 1,4990 km |
| 0.1 / 0,1 ms | 29.9792 / 29,9792 km | 29.9792 / 29,9792 km | 0.05 / 0,05 ms | 14.9896 / 14,9896 km |
| 1 / 1 ms | 299.7925 / 299,7925 km | 299.7925 / 299,7925 km | 0.5 / 0,5 ms | 149.8962 / 149,8962 km |
| 10 / 10 ms | 2,997.9246 / 2.997,9246 km | 2,997.9246 / 2.997,9246 km | 5 / 5 ms | 1,498.9623 / 1.498,9623 km |
| 100 / 100 ms | 29,979.2458 / 29.979,2458 km | 29,979.2458 / 29.979,2458 km | 50 / 50 ms | 14,989.6229 / 14.989,6229 km |

| Assumed max range / Alcance máximo assumido | Minimum period without wrap / Período mínimo sem volta |
|---:|---:|
| 1 / 1 km | 0.003336 / 0,003336 ms |
| 10 / 10 km | 0.033356 / 0,033356 ms |
| 100 / 100 km | 0.333564 / 0,333564 ms |
| 1,000 / 1.000 km | 3.335641 / 3,335641 ms |
| 2,000 / 2.000 km | 6.671282 / 6,671282 ms |

| Assumed baseline / Linha de base assumida | Max arrival-time difference / Maior diferença de chegada | Minimum period without wrap / Período mínimo sem volta |
|---:|---:|---:|
| 10 / 10 km | 0.033356 / 0,033356 ms | 0.033356 / 0,033356 ms |
| 100 / 100 km | 0.333564 / 0,333564 ms | 0.333564 / 0,333564 ms |
| 1,000 / 1.000 km | 3.335641 / 3,335641 ms | 3.335641 / 3,335641 ms |

Reading: repetition is a cold-start bill. An assumed 0.1 ms period repeats ranges every about 29.98 km, so a receiver starting without coarse time better than 50 µs (or a prior position better than about 14.99 km) cannot tell which cycle it is on, and guessing wrong is a roughly 30 km jump, not noise; an assumed 1 ms period relaxes coarse time to 0.5 ms and repeats only at about 299.79 km, while 10 ms is effectively unambiguous at national scale (about 2,997.92 km) at the price of fewer occasions. For time differences the baseline decides: an assumed 1,000 km transmitter baseline can produce arrival differences up to about 3.34 ms, so any period at or below that wraps somewhere in the service area, whereas an assumed 100 km baseline wraps only below about 0.33 ms. Consequences for the plan: each layer declares repetition period, unambiguous range, the cold-start coarse time/position source and its accuracy, degraded-and-declared behaviour when that source is absent (the crisis case, when network time and GNSS may both be gone), and pilot test vectors that force cycle wrap; a fine-accuracy claim that silently assumes the cycle was already known overstates cold-start performance.

Leitura: repetição é conta de partida a frio. Período assumido de 0,1 ms repete distâncias a cada cerca de 29,98 km, logo receptor que parte sem tempo grosseiro melhor que 50 µs (ou posição prévia melhor que cerca de 14,99 km) não sabe em que ciclo está, e chutar errado é salto de cerca de 30 km, não ruído; período assumido de 1 ms relaxa o tempo grosseiro para 0,5 ms e só repete a cerca de 299,79 km, enquanto 10 ms é efetivamente não ambíguo em escala nacional (cerca de 2.997,92 km) ao preço de menos ocasiões. Em diferença de tempo quem decide é a linha de base: linha de base assumida de 1.000 km entre transmissores pode gerar diferenças de chegada de até cerca de 3,34 ms, logo qualquer período igual ou menor dá a volta em algum ponto da área de serviço, enquanto linha de base assumida de 100 km só dá a volta abaixo de cerca de 0,33 ms. Consequências para o plano: cada camada declara período de repetição, alcance não ambíguo, fonte e precisão do tempo/posição grosseiros de partida a frio, comportamento degradado e declarado quando essa fonte falta (o caso de crise, quando tempo de rede e GNSS podem ter sumido juntos) e vetores de teste do piloto que forçam a volta de ciclo; afirmação de precisão fina que pressupõe em silêncio o ciclo já conhecido superestima o desempenho de partida a frio.

## Channel sharing: time division pays propagation guard / Compartilhamento do canal: divisão no tempo paga guarda de propagação

Exact arithmetic, not a measurement. If the transmitters a receiver hears share one channel in time, each slot must hold the signal plus a guard at least as long as the spread of propagation delays across the service area, about max range/c: a receiver next to one transmitter hears it almost at once, while the previous slot's signal from the far edge of the service area is still arriving. The cycle is transmitter count times slot, the update rate is its inverse, and the measurements inside one fix span the whole cycle, so a moving user is in a different place for the first and last measurement unless all are referred to a common epoch. Signal durations, ranges, counts, targets and speeds below are stated sensitivity assumptions, not a claim about any deployed signal.

Aritmética exata, não medição. Se os transmissores que um receptor ouve dividem um canal no tempo, cada slot precisa caber o sinal mais uma guarda pelo menos tão longa quanto a dispersão dos atrasos de propagação na área de serviço, cerca de alcance máximo/c: receptor colado num transmissor o ouve quase na hora, enquanto o sinal do slot anterior, vindo da borda distante da área, ainda está chegando. O ciclo é contagem de transmissores vezes slot, a taxa de atualização é o inverso dele, e as medições de uma posição atravessam o ciclo inteiro, logo usuário em movimento está em lugar diferente na primeira e na última medição, salvo se todas forem referidas a uma época comum. Durações de sinal, alcances, contagens, metas e velocidades abaixo são premissas declaradas de sensibilidade, não afirmação sobre sinal implantado algum.

| Assumed max range / Alcance máximo assumido | Guard / Guarda | Guard share of slot / Parcela da guarda no slot | Slot (1 ms signal / sinal de 1 ms) | Cycle, 10 transmitters / Ciclo, 10 transmissores | Max update rate / Taxa máxima de atualização |
|---:|---:|---:|---:|---:|---:|
| 1 / 1 km | 0.003336 / 0,003336 ms | 0.33 / 0,33% | 1.003336 / 1,003336 ms | 10.0334 / 10,0334 ms | 99.668 / 99,668 Hz |
| 10 / 10 km | 0.033356 / 0,033356 ms | 3.23 / 3,23% | 1.033356 / 1,033356 ms | 10.3336 / 10,3336 ms | 96.772 / 96,772 Hz |
| 100 / 100 km | 0.333564 / 0,333564 ms | 25.01 / 25,01% | 1.333564 / 1,333564 ms | 13.3356 / 13,3356 ms | 74.987 / 74,987 Hz |
| 1,000 / 1.000 km | 3.335641 / 3,335641 ms | 76.94 / 76,94% | 4.335641 / 4,335641 ms | 43.3564 / 43,3564 ms | 23.065 / 23,065 Hz |

| Assumed transmitters at 1,000 km / Transmissores assumidos a 1.000 km | Cycle / Ciclo | Max update rate / Taxa máxima de atualização | Skew at 5 km/h / Deslocamento a 5 km/h | Skew at 100 km/h / Deslocamento a 100 km/h |
|---:|---:|---:|---:|---:|
| 4 / 4 | 17.3426 / 17,3426 ms | 57.662 / 57,662 Hz | 0.0241 / 0,0241 m | 0.4817 / 0,4817 m |
| 6 / 6 | 26.0138 / 26,0138 ms | 38.441 / 38,441 Hz | 0.0361 / 0,0361 m | 0.7226 / 0,7226 m |
| 10 / 10 | 43.3564 / 43,3564 ms | 23.065 / 23,065 Hz | 0.0602 / 0,0602 m | 1.2043 / 1,2043 m |
| 20 / 20 | 86.7128 / 86,7128 ms | 11.532 / 11,532 Hz | 0.1204 / 0,1204 m | 2.4087 / 2,4087 m |
| 40 / 40 | 173.4256 / 173,4256 ms | 5.766 / 5,766 Hz | 0.2409 / 0,2409 m | 4.8174 / 4,8174 m |

| Assumed signal duration at 100 km, 10 transmitters / Duração de sinal assumida a 100 km, 10 transmissores | Slot / Slot | Cycle / Ciclo | Max update rate / Taxa máxima de atualização |
|---:|---:|---:|---:|
| 0.1 / 0,1 ms | 0.433564 / 0,433564 ms | 4.3356 / 4,3356 ms | 230.646 / 230,646 Hz |
| 1 / 1 ms | 1.333564 / 1,333564 ms | 13.3356 / 13,3356 ms | 74.987 / 74,987 Hz |
| 10 / 10 ms | 10.333564 / 10,333564 ms | 103.3356 / 103,3356 ms | 9.677 / 9,677 Hz |
| 100 / 100 ms | 100.333564 / 100,333564 ms | 1,003.3356 / 1.003,3356 ms | 0.997 / 0,997 Hz |

| Assumed update-rate target at 1,000 km / Meta de taxa assumida a 1.000 km | Max time-shared transmitters / Máximo de transmissores divididos no tempo |
|---:|---:|
| 1 / 1 Hz | 230 / 230 |
| 10 / 10 Hz | 23 / 23 |
| 100 / 100 Hz | 2 / 2 |

Reading: guard time is where range taxes update rate. With an assumed 1 ms signal, ten time-shared transmitters cycle in about 10.03 ms at an assumed 1 km range (about 99.7 fixes/s, guard about 0.33% of the slot) but need about 43.36 ms at an assumed 1,000 km (about 23.1/s), because about 77% of every slot is guard waiting for the far edge of the service area to finish arriving. Redundancy and rate trade directly: at 1,000 km, going from the minimum four transmitters to forty cuts the rate from about 57.7 Hz to about 5.77 Hz and stretches the first-to-last measurement skew for an assumed 100 km/h user from about 0.48 m to about 4.82 m, so a solver that treats the cycle as one instant builds that motion into the fix. The hard edge is the target table: an assumed 100 Hz update at 1,000 km admits at most two time-shared transmitters, below the four a pseudorange fix needs, so that combination cannot be promised in time division at all, while 10 Hz admits at most 23. A long signal taxes itself the same way: an assumed 100 ms signal at 100 km with ten transmitters allows only about one fix per second. Consequences for the plan: each layer declares its sharing scheme (time, code or frequency), slot and guard budget against max range, update rate at the transmitter count its coverage promises rather than at the minimum, common-epoch referral of every measurement, and the rate cost of each added redundant transmitter; code/frequency sharing must declare its own bill (codes, spectrum, near-far range) instead of inheriting time division's numbers.

Leitura: a guarda é onde o alcance cobra a taxa de atualização. Com sinal assumido de 1 ms, dez transmissores divididos no tempo ciclam em cerca de 10,03 ms a alcance assumido de 1 km (cerca de 99,7 posições/s, guarda de cerca de 0,33% do slot), mas precisam de cerca de 43,36 ms a 1.000 km assumidos (cerca de 23,1/s), porque cerca de 77% de cada slot é guarda esperando a borda distante da área de serviço terminar de chegar. Redundância e taxa trocam direto: a 1.000 km, sair do mínimo de quatro transmissores para quarenta corta a taxa de cerca de 57,7 Hz para cerca de 5,77 Hz e estica o deslocamento entre primeira e última medição de usuário assumido a 100 km/h de cerca de 0,48 m para cerca de 4,82 m, logo resolvedor que trata o ciclo como um instante só embute esse movimento na posição. A borda dura é a tabela de metas: atualização assumida de 100 Hz a 1.000 km admite no máximo dois transmissores divididos no tempo, abaixo dos quatro que pseudodistância exige, logo essa combinação não pode ser prometida em divisão no tempo de jeito nenhum, enquanto 10 Hz admite no máximo 23. Sinal longo se cobra do mesmo jeito: sinal assumido de 100 ms a 100 km com dez transmissores permite só cerca de uma posição por segundo. Consequências para o plano: cada camada declara esquema de compartilhamento (tempo, código ou frequência), orçamento de slot e guarda contra o alcance máximo, taxa de atualização na contagem de transmissores que sua cobertura promete — não no mínimo —, referência de cada medição a época comum e o custo em taxa de cada transmissor redundante somado; divisão por código/frequência declara a própria conta (códigos, espectro, faixa perto-longe) em vez de herdar os números da divisão no tempo.

## Time scale and leap seconds: bookkeeping error dwarfs the budget / Escala de tempo e segundos bissextos: erro de contabilidade esmaga o orçamento

Exact arithmetic, not a measurement. Each layer must say which time scale its timestamps live in: a continuous scale with no leap seconds, or civil time (UTC), where an inserted leap second repeats/skips a labelled second. A stale leap table, a mixed fleet or a different leap policy makes part of the system disagree by whole seconds; smearing the leap trades the step for a frequency error and still leaves mismatched ends disagreeing mid-event. Counts, durations, speeds and budgets below are stated sensitivity assumptions, not a claim about any deployed clock or announced leap second.

Aritmética exata, não medição. Cada camada precisa dizer em que escala de tempo seus carimbos vivem: escala contínua sem segundos bissextos ou tempo civil (UTC), em que segundo bissexto inserido repete/pula um segundo rotulado. Tabela vencida, frota mista ou política diferente faz parte do sistema discordar por segundos inteiros; espalhar o segundo (smear) troca o degrau por erro de frequência e ainda deixa pontas desencontradas discordando no meio do evento. Contagens, durações, velocidades e orçamentos abaixo são premissas declaradas de sensibilidade, não afirmação sobre relógio implantado nem segundo bissexto anunciado algum.

| Assumed missed leap seconds / Segundos bissextos perdidos assumidos | Offset error / Erro de deslocamento | One-way pseudorange error / Erro de pseudodistância de ida |
|---:|---:|---:|
| 1 / 1 | 1 / 1 s | 299,792.458 / 299.792,458 km |
| 2 / 2 | 2 / 2 s | 599,584.916 / 599.584,916 km |
| 5 / 5 | 5 / 5 s | 1,498,962.290 / 1.498.962,290 km |
| 18 / 18 | 18 / 18 s | 5,396,264.244 / 5.396.264,244 km |

| Assumed smear duration / Duração de smear assumida | Rate error / Erro de frequência | Max disagreement vs. a step / Discordância máxima contra o degrau | Pseudorange equivalent / Equivalente em pseudodistância |
|---:|---:|---:|---:|
| 1 / 1 h | 277.7778 / 277,7778 ppm | 0.5 / 0,5 s | 149,896.229 / 149.896,229 km |
| 12 / 12 h | 23.1481 / 23,1481 ppm | 0.5 / 0,5 s | 149,896.229 / 149.896,229 km |
| 24 / 24 h | 11.5741 / 11,5741 ppm | 0.5 / 0,5 s | 149,896.229 / 149.896,229 km |
| 168 / 168 h | 1.6534 / 1,6534 ppm | 0.5 / 0,5 s | 149,896.229 / 149.896,229 km |

| Assumed speed / Velocidade assumida | Travel inside a repeated second / Deslocamento dentro do segundo repetido |
|---:|---:|
| 5 / 5 km/h | 1.3889 / 1,3889 m |
| 30 / 30 km/h | 8.3333 / 8,3333 m |
| 100 / 100 km/h | 27.7778 / 27,7778 m |

| Assumed range budget / Orçamento de distância assumido | Max differential offset / Deslocamento diferencial máximo | Fraction of one leap second / Fração de um segundo bissexto |
|---:|---:|---:|
| 0.1 / 0,1 m | 0.3336 / 0,3336 ns | 3.34e-10 / 3,34e-10 |
| 1 / 1 m | 3.3356 / 3,3356 ns | 3.34e-9 / 3,34e-9 |
| 3 / 3 m | 10.0069 / 10,0069 ns | 1.00e-8 / 1,00e-8 |
| 10 / 10 m | 33.3564 / 33,3564 ns | 3.34e-8 / 3,34e-8 |

Reading: this is the largest error in the whole budget and it comes from a calendar, not from physics. One assumed missed leap second is about 299,792 km of one-way pseudorange, and an assumed 18 is about 5.40 million km; no solver averages that away, it can only hide a fully common offset inside the estimated clock bias while still delivering time wrong by the whole amount. Smearing does not shrink the disagreement, it reschedules it: an assumed 1 s over 24 h runs the clock about 11.57 ppm off rate (11,574 ppb, far above oscillator drift budgets) and any end that steps, or smears on a different schedule, disagrees by up to about 0.5 s — about 149,896 km — mid-event. Even the benign case costs: timestamps inside a repeated labelled second are ambiguous by up to 1 s, about 27.78 m of travel at an assumed 100 km/h, which corrupts ordering, age and dead-reckoning hand-off unless the scale disambiguates them. Set against a 3 m range budget, which allows only about 10.01 ns of differential disagreement — about 1e-8 of one leap second — the conclusion is that agreement on the scale must be effectively exact. Consequences for the plan: each layer declares its time scale, leap-table epoch and validity window, how a receiver with an expired table degrades and declares it, smear policy or its explicit absence, behaviour across the event (including the repeated second), and pilot test vectors that cross a leap second with mixed policies; assistance data that carries time must carry its scale and table epoch with it.

Leitura: este é o maior erro de todo o orçamento e vem de um calendário, não da física. Um segundo bissexto perdido assumido são cerca de 299.792 km de pseudodistância de ida, e 18 assumidos são cerca de 5,40 milhões de km; nenhum resolvedor tira média disso, só consegue esconder deslocamento totalmente comum dentro do viés de relógio estimado, entregando ainda assim tempo errado pelo valor inteiro. Espalhar não encolhe a discordância, reagenda ela: 1 s assumido em 24 h roda o relógio cerca de 11,57 ppm fora da frequência (11.574 ppb, muito acima de orçamentos de deriva de oscilador) e qualquer ponta que dê o degrau, ou espalhe em outra agenda, discorda até cerca de 0,5 s — cerca de 149.896 km — no meio do evento. Até o caso benigno cobra: carimbos dentro de segundo rotulado repetido são ambíguos em até 1 s, cerca de 27,78 m de deslocamento a 100 km/h assumidos, o que corrompe ordenação, idade e passagem para navegação estimada, salvo se a escala desambiguar. Contra orçamento de distância de 3 m, que permite só cerca de 10,01 ns de discordância diferencial — cerca de 1e-8 de um segundo bissexto —, a conclusão é que o acordo sobre a escala precisa ser efetivamente exato. Consequências para o plano: cada camada declara sua escala de tempo, época e validade da tabela de segundos bissextos, como receptor com tabela vencida degrada e declara isso, política de smear ou sua ausência explícita, comportamento através do evento (incluindo o segundo repetido) e vetores de teste do piloto que atravessam um segundo bissexto com políticas mistas; dado de assistência que carrega tempo carrega junto sua escala e época de tabela.

## Datum epoch and crustal motion: coordinates have a date / Época do datum e movimento da crosta: coordenada tem data

Exact arithmetic, not a measurement. Transmitter and map coordinates live in a reference frame at a stated epoch, and the ground moves: a coordinate surveyed at one epoch and used at another without propagation is displaced by velocity times epoch gap. Motion common to every transmitter and the map cancels; mixing epochs shifts the whole fix against the map with no residual signature, differential motion between sites distorts the geometry, and propagating to a common epoch with a velocity model leaves only velocity uncertainty times horizon. Velocities, gaps and budgets below are stated sensitivity assumptions, not a claim about the motion of any Brazilian site.

Aritmética exata, não medição. Coordenadas de transmissor e de mapa vivem num referencial numa época declarada, e o solo se move: coordenada levantada numa época e usada noutra sem propagação desloca velocidade vezes intervalo de época. Movimento comum a todos os transmissores e ao mapa cancela; misturar épocas desloca a posição inteira contra o mapa sem assinatura em resíduo, movimento diferencial entre sítios distorce a geometria, e propagar a época comum com modelo de velocidade deixa só incerteza de velocidade vezes horizonte. Velocidades, intervalos e orçamentos abaixo são premissas declaradas de sensibilidade, não afirmação sobre o movimento de sítio brasileiro algum.

| Assumed epoch gap / Intervalo de época assumido | Displacement at 10 mm/year / Deslocamento a 10 mm/ano | At 20 mm/year / A 20 mm/ano | At 30 mm/year / A 30 mm/ano | At 50 mm/year / A 50 mm/ano |
|---:|---:|---:|---:|---:|
| 1 / 1 year / ano | 0.01 / 0,01 m | 0.02 / 0,02 m | 0.03 / 0,03 m | 0.05 / 0,05 m |
| 5 / 5 years / anos | 0.05 / 0,05 m | 0.1 / 0,1 m | 0.15 / 0,15 m | 0.25 / 0,25 m |
| 10 / 10 years / anos | 0.1 / 0,1 m | 0.2 / 0,2 m | 0.3 / 0,3 m | 0.5 / 0,5 m |
| 25 / 25 years / anos | 0.25 / 0,25 m | 0.5 / 0,5 m | 0.75 / 0,75 m | 1.25 / 1,25 m |
| 50 / 50 years / anos | 0.5 / 0,5 m | 1.0 / 1,0 m | 1.5 / 1,5 m | 2.5 / 2,5 m |

| Assumed position budget / Orçamento de posição assumido | Max epoch gap at 10 mm/year / Intervalo máximo a 10 mm/ano | At 20 mm/year / A 20 mm/ano | At 30 mm/year / A 30 mm/ano | At 50 mm/year / A 50 mm/ano |
|---:|---:|---:|---:|---:|
| 0.1 / 0,1 m | 10 / 10 years / anos | 5 / 5 years / anos | 3.3333 / 3,3333 years / anos | 2 / 2 years / anos |
| 0.3 / 0,3 m | 30 / 30 years / anos | 15 / 15 years / anos | 10 / 10 years / anos | 6 / 6 years / anos |
| 1 / 1 m | 100 / 100 years / anos | 50 / 50 years / anos | 33.3333 / 33,3333 years / anos | 20 / 20 years / anos |
| 3 / 3 m | 300 / 300 years / anos | 150 / 150 years / anos | 100 / 100 years / anos | 60 / 60 years / anos |

| Assumed epoch gap / Intervalo de época assumido | Differential displacement at 1 mm/year / Deslocamento diferencial a 1 mm/ano | At 5 mm/year / A 5 mm/ano | At 10 mm/year / A 10 mm/ano |
|---:|---:|---:|---:|
| 10 / 10 years / anos | 0.01 / 0,01 m | 0.05 / 0,05 m | 0.1 / 0,1 m |
| 25 / 25 years / anos | 0.025 / 0,025 m | 0.125 / 0,125 m | 0.25 / 0,25 m |
| 50 / 50 years / anos | 0.05 / 0,05 m | 0.25 / 0,25 m | 0.5 / 0,5 m |

| Assumed propagation horizon / Horizonte de propagação assumido | Residual at 1 mm/year uncertainty / Resíduo com incerteza de 1 mm/ano | At 3 mm/year / A 3 mm/ano | At 10 mm/year / A 10 mm/ano |
|---:|---:|---:|---:|
| 10 / 10 years / anos | 0.01 / 0,01 m | 0.03 / 0,03 m | 0.1 / 0,1 m |
| 25 / 25 years / anos | 0.025 / 0,025 m | 0.075 / 0,075 m | 0.25 / 0,25 m |
| 50 / 50 years / anos | 0.05 / 0,05 m | 0.15 / 0,15 m | 0.5 / 0,5 m |

Reading: this error is slow, silent and entirely bookkeeping. At an assumed 30 mm/year, an assumed 25-year epoch gap between assistance coordinates and the map is 0.75 m of common shift — invisible in residuals, irrelevant to a 30 m urban budget, and fatal to a 0.1 m precise layer, which exhausts its budget in about 3.33 years of gap at that velocity; even a 1 m budget allows only about 33.3 years, well inside the lifetime of a national network and its maps. Differential motion is the geometry tax: an assumed 5 mm/year between sites is 0.125 m of relative displacement over 25 years that no common-shift correction removes. Propagation is cheap insurance: carrying every coordinate to a common epoch with a velocity model turns centimetres-per-year of motion into millimetres-per-year of uncertainty — an assumed 3 mm/year of velocity uncertainty leaves 0.075 m after 25 years instead of 0.75 m unpropagated. Consequences for the plan: assistance data, maps and every layer declare reference frame, coordinate epoch, velocity model and its uncertainty; fixes are delivered at a declared epoch; mixed-epoch inputs are propagated before use or rejected; and the re-survey cadence is derived from the position budget and the site velocity, not from habit.

Leitura: este erro é lento, silencioso e inteiramente de contabilidade. A 30 mm/ano assumidos, intervalo de época assumido de 25 anos entre coordenadas de assistência e o mapa são 0,75 m de deslocamento comum — invisível em resíduos, irrelevante para orçamento urbano de 30 m e fatal para camada precisa de 0,1 m, que consome o orçamento em cerca de 3,33 anos de intervalo a essa velocidade; mesmo orçamento de 1 m permite só cerca de 33,3 anos, bem dentro da vida útil de uma rede nacional e de seus mapas. Movimento diferencial é o imposto sobre a geometria: 5 mm/ano assumidos entre sítios são 0,125 m de deslocamento relativo em 25 anos que nenhuma correção de deslocamento comum remove. Propagação é seguro barato: levar toda coordenada a época comum com modelo de velocidade transforma centímetros por ano de movimento em milímetros por ano de incerteza — 3 mm/ano de incerteza de velocidade assumidos deixam 0,075 m após 25 anos em vez de 0,75 m sem propagação. Consequências para o plano: dados de assistência, mapas e cada camada declaram referencial, época da coordenada, modelo de velocidade e sua incerteza; posições são entregues numa época declarada; entradas de épocas mistas são propagadas antes do uso ou rejeitadas; e a cadência de novo levantamento deriva do orçamento de posição e da velocidade do sítio, não do hábito.

## Polarization mismatch: the handset points wherever it points / Descasamento de polarização: o aparelho aponta para onde aponta

Exact arithmetic, not a measurement. A linearly polarized signal received by a linearly polarized antenna misaligned by an angle theta delivers a power factor of cos²(theta). The mean over uniformly random orientations is a benign-looking factor 0.5 (−3.01 dB), but the tail is the design problem; circular polarization at one end costs a fixed 3.01 dB at every rotation angle and removes the tail, while two orthogonal linear antennas, best-of selected, cap the loss at 3.01 dB and ideally combined recover the full power (cos² + sin² = 1). Angles, thresholds and exponents below are stated sensitivity assumptions, not a claim about any handset, antenna or deployed signal.

Aritmética exata, não medição. Sinal de polarização linear recebido por antena de polarização linear desalinhada de um ângulo teta entrega fator de potência cos²(teta). A média sobre orientações uniformes parece benigna (fator 0,5, −3,01 dB), mas a cauda é o problema de projeto; polarização circular numa ponta custa 3,01 dB fixos em todo ângulo de rotação e elimina a cauda, enquanto duas antenas lineares ortogonais, escolhida a melhor, limitam a perda a 3,01 dB e, combinadas idealmente, recuperam a potência inteira (cos² + sen² = 1). Ângulos, limiares e expoentes abaixo são premissas declaradas de sensibilidade, não afirmação sobre aparelho, antena ou sinal implantado algum.

| Assumed misalignment / Desalinhamento assumido | Power factor / Fator de potência | Loss / Perda | Range factor, exponent 2.0 / Fator de alcance, expoente 2,0 | Range factor, exponent 3.5 / Fator de alcance, expoente 3,5 | Best of two orthogonal, loss / Melhor de duas ortogonais, perda |
|---:|---:|---:|---:|---:|---:|
| 0 / 0° | 1.0 / 1,0 | 0.0 / 0,0 dB | 1.0 / 1,0 | 1.0 / 1,0 | 0.0 / 0,0 dB |
| 15 / 15° | 0.933 / 0,933 | 0.3011 / 0,3011 dB | 0.9659 / 0,9659 | 0.9804 / 0,9804 | 0.3011 / 0,3011 dB |
| 30 / 30° | 0.75 / 0,75 | 1.2494 / 1,2494 dB | 0.866 / 0,866 | 0.9211 / 0,9211 | 1.2494 / 1,2494 dB |
| 45 / 45° | 0.5 / 0,5 | 3.0103 / 3,0103 dB | 0.7071 / 0,7071 | 0.8203 / 0,8203 | 3.0103 / 3,0103 dB |
| 60 / 60° | 0.25 / 0,25 | 6.0206 / 6,0206 dB | 0.5 / 0,5 | 0.673 / 0,673 | 1.2494 / 1,2494 dB |
| 75 / 75° | 0.067 / 0,067 | 11.7401 / 11,7401 dB | 0.2588 / 0,2588 | 0.4619 / 0,4619 | 0.3011 / 0,3011 dB |
| 80 / 80° | 0.0302 / 0,0302 | 15.2066 / 15,2066 dB | 0.1736 / 0,1736 | 0.3677 / 0,3677 | 0.133 / 0,133 dB |
| 85 / 85° | 0.0076 / 0,0076 | 21.1941 / 21,1941 dB | 0.0872 / 0,0872 | 0.248 / 0,248 | 0.0331 / 0,0331 dB |

| Assumed loss threshold / Limiar de perda assumido | Fraction of uniform orientations exceeding it / Fração das orientações uniformes acima dele |
|---:|---:|
| 3 / 3 dB | 0.5008 / 0,5008 |
| 6 / 6 dB | 0.3342 / 0,3342 |
| 10 / 10 dB | 0.2048 / 0,2048 |
| 15 / 15 dB | 0.1138 / 0,1138 |
| 20 / 20 dB | 0.0638 / 0,0638 |
| 30 / 30 dB | 0.0201 / 0,0201 |

Reading: this loss needs no jammer, no building and no failure — only a handset held at an angle. At an assumed 60° of misalignment the link loses 6.02 dB and half its free-space range; at an assumed 85° it loses 21.19 dB and keeps about 8.72% of that range. Writing the budget at the uniform-orientation mean (−3.01 dB) hides the tail: about 20.48% of orientations lose more than an assumed 10 dB and about 6.38% more than an assumed 20 dB, so coverage claimed at the mean is coverage denied to roughly one user in five at the 10 dB line, with the denied users determined by grip, not geography. The cures are priced in the same currency: circular polarization at one end pays a fixed 3.01 dB at every angle and deletes the tail; two orthogonal linear antennas cap best-of loss at 3.01 dB and, ideally combined, recover the full power. Consequences for the plan: each layer declares transmitter polarization, handset diversity or its absence, and the orientation percentile its coverage claim is written at; pilot coverage tests rotate the handset across grips and body shadowing instead of aligning it on a bench; and any layer that cannot afford either cure must carry the tail explicitly in its link budget.

Leitura: esta perda não precisa de bloqueador, prédio nem falha — só de aparelho segurado num ângulo. A 60° assumidos de desalinhamento o enlace perde 6,02 dB e metade do alcance em espaço livre; a 85° assumidos perde 21,19 dB e mantém cerca de 8,72% desse alcance. Escrever o orçamento na média das orientações uniformes (−3,01 dB) esconde a cauda: cerca de 20,48% das orientações perdem mais de 10 dB assumidos e cerca de 6,38% mais de 20 dB, logo cobertura alegada na média é cobertura negada a cerca de um usuário em cinco na linha dos 10 dB, com os negados determinados pela pegada, não pela geografia. As curas são precificadas na mesma moeda: polarização circular numa ponta paga 3,01 dB fixos em todo ângulo e apaga a cauda; duas antenas lineares ortogonais limitam a perda da melhor a 3,01 dB e, combinadas idealmente, recuperam a potência inteira. Consequências para o plano: cada camada declara polarização do transmissor, diversidade no aparelho ou sua ausência e o percentil de orientação em que a alegação de cobertura é escrita; testes de cobertura do piloto giram o aparelho em pegadas e com sombra do corpo em vez de alinhá-lo na bancada; e camada que não pode pagar nenhuma das curas carrega a cauda explicitamente no orçamento de enlace.

## Fading margin: coverage at mean power is not coverage / Margem de desvanecimento: cobertura na potência média não é cobertura

Exact arithmetic under an assumed Rayleigh model, not a measurement. Where no dominant direct path exists, received power is exponentially distributed about its mean, so a link whose mean sits M dB above the usability threshold is below that threshold a fraction 1 − exp(−10^(−M/10)) of the time. Margins, targets and exponents below are stated sensitivity assumptions, not a claim about any band or site; a dominant direct path fades far less than Rayleigh, which is exactly what the pilot must measure per stratum.

Aritmética exata sob modelo de Rayleigh assumido, não medição. Onde não há caminho direto dominante, a potência recebida se distribui exponencialmente em torno da média, logo enlace cuja média está M dB acima do limiar de uso fica abaixo desse limiar uma fração 1 − exp(−10^(−M/10)) do tempo. Margens, metas e expoentes abaixo são premissas declaradas de sensibilidade, não afirmação sobre faixa ou sítio algum; caminho direto dominante desvanece bem menos que Rayleigh, e é exatamente isso que o piloto deve medir por estrato.

| Assumed margin / Margem assumida | Single-link outage / Indisponibilidade de um enlace | Two-branch selection outage / Indisponibilidade, melhor de dois ramos | Fix failure, any 4 of 6 / Falha de posição, quaisquer 4 de 6 | Range factor, exponent 2.0 / Fator de alcance, expoente 2,0 | Range factor, exponent 3.5 / Fator de alcance, expoente 3,5 |
|---:|---:|---:|---:|---:|---:|
| 0 / 0 dB | 0.632121 / 0,632121 | 0.399576 / 0,399576 | 0.862189 / 0,862189 | 1.0 / 1,0 | 1.0 / 1,0 |
| 3 / 3 dB | 0.394189 / 0,394189 | 0.155385 / 0,155385 | 0.443632 / 0,443632 | 0.7079 / 0,7079 | 0.8209 / 0,8209 |
| 5 / 5 dB | 0.271107 / 0,271107 | 0.073499 / 0,073499 | 0.20418 / 0,20418 | 0.5623 / 0,5623 | 0.7197 / 0,7197 |
| 10 / 10 dB | 0.095163 / 0,095163 | 0.009056 / 0,009056 | 0.013819 / 0,013819 | 0.3162 / 0,3162 | 0.5179 / 0,5179 |
| 15 / 15 dB | 0.031128 / 0,031128 | 0.000969 / 0,000969 | 0.000562 / 0,000562 | 0.1778 / 0,1778 | 0.3728 / 0,3728 |
| 20 / 20 dB | 0.00995 / 0,00995 | 0.000099 / 0,000099 | 0.000019 / 0,000019 | 0.1 / 0,1 | 0.2683 / 0,2683 |
| 25 / 25 dB | 0.003157 / 0,003157 | 0.00001 / 0,00001 | 0.000001 / 0,000001 | 0.0562 / 0,0562 | 0.1931 / 0,1931 |
| 30 / 30 dB | 0.001 / 0,001 | 0.000001 / 0,000001 | 0.0 / 0,0 | 0.0316 / 0,0316 | 0.1389 / 0,1389 |

| Assumed outage target / Meta de indisponibilidade assumida | Margin, single link / Margem, um enlace | Margin, two-branch selection / Margem, melhor de dois ramos | Margin, any 4 of 6 / Margem, quaisquer 4 de 6 |
|---:|---:|---:|---:|
| 0.1 / 0,1 | 9.7732 / 9,7732 dB | 4.2007 / 4,2007 dB | 6.4921 / 6,4921 dB |
| 0.05 / 0,05 | 12.8994 / 12,8994 dB | 5.9671 / 5,9671 dB | 7.7925 / 7,7925 dB |
| 0.01 / 0,01 | 19.9782 / 19,9782 dB | 9.7732 / 9,7732 dB | 10.5288 / 10,5288 dB |
| 0.001 / 0,001 | 29.9978 / 29,9978 dB | 14.9304 / 14,9304 dB | 14.1281 / 14,1281 dB |
| 0.0001 / 0,0001 | 39.9998 / 39,9998 dB | 19.9782 / 19,9782 dB | 17.5755 / 17,5755 dB |

Reading: a coverage map drawn where mean received power equals the threshold is a map of places unusable about 63.21% of the time under the assumed Rayleigh model, and even an assumed 10 dB of margin leaves a single link down about 9.52% of the time. Availability is expensive in margin alone — about 19.98 dB for 99% on one link, about 30.00 dB for 99.9%, roughly 10 dB per extra nine — and margin is bought with range, an assumed 20 dB shrinking usable radius to 10% at exponent 2 and about 26.8% at 3.5, so mean-power area claims overstate by the square. Diversity and redundancy are the cheaper currency: two independent branches square the outage (99% at about 9.77 dB) and any 4 of an assumed 6 transmitters in range reach 99% fix availability at about 10.53 dB, provided fades are independent — a shared obstruction, grip or body shadow breaks that proviso and must be measured, not assumed. Consequences for the plan: each layer declares per stratum the measured fading distribution, the margin in its link budget and the availability percentile of its coverage claim; no coverage figure is published at mean power.

Leitura: mapa de cobertura desenhado onde a potência média recebida iguala o limiar é mapa de lugares inutilizáveis cerca de 63,21% do tempo sob o modelo de Rayleigh assumido, e mesmo 10 dB assumidos de margem deixam um enlace fora cerca de 9,52% do tempo. Disponibilidade sai cara só em margem — cerca de 19,98 dB para 99% num enlace, cerca de 30,00 dB para 99,9%, perto de 10 dB por nove extra — e margem se compra com alcance, 20 dB assumidos encolhendo o raio utilizável a 10% com expoente 2 e a cerca de 26,8% com 3,5, logo alegações de área na potência média superestimam pelo quadrado. Diversidade e redundância são a moeda mais barata: dois ramos independentes elevam a indisponibilidade ao quadrado (99% com cerca de 9,77 dB) e quaisquer 4 de 6 transmissores assumidos ao alcance chegam a 99% de disponibilidade de posição com cerca de 10,53 dB, desde que os desvanecimentos sejam independentes — obstrução, pegada ou sombra do corpo compartilhadas quebram essa condição, que deve ser medida, não assumida. Consequências para o plano: cada camada declara por estrato a distribuição de desvanecimento medida, a margem no orçamento de enlace e o percentil de disponibilidade da alegação de cobertura; nenhum número de cobertura é publicado na potência média.

## Shadowing margin: the median map leaves half the places out / Margem de sombreamento: o mapa na mediana deixa metade dos lugares de fora

Exact arithmetic under an assumed lognormal model, not a measurement. Slow shadowing by buildings, terrain and the body scatters received power, in dB, about its local median with an assumed standard deviation sigma. A coverage edge drawn at the median (assumed 0 dB margin) serves only 50% of locations at that radius, however long the receiver averages over time: shadowing is a property of place, not of time, so the fast-fading margin does not buy it back. Location availability A needs margin z(A) times sigma. Sigmas, margins and exponents below are stated sensitivity assumptions, not a claim about any band, city or site.

Aritmética exata sob modelo lognormal assumido, não medição. O sombreamento lento por prédios, relevo e corpo espalha a potência recebida, em dB, em torno da mediana local com desvio-padrão sigma assumido. Borda de cobertura desenhada na mediana (margem assumida de 0 dB) atende só 50% dos lugares naquele raio, por mais que o receptor faça média no tempo: sombreamento é propriedade do lugar, não do tempo, logo a margem de desvanecimento rápido não o compra de volta. Disponibilidade de lugar A pede margem de z(A) vezes sigma. Sigmas, margens e expoentes abaixo são premissas declaradas de sensibilidade, não afirmação sobre faixa, cidade ou sítio algum.

| Assumed sigma / Sigma assumido | Unserved locations, 0 dB margin / Lugares sem atendimento, margem 0 dB | 5 dB / 5 dB | 10 dB / 10 dB | 15 dB / 15 dB | 20 dB / 20 dB |
|---:|---:|---:|---:|---:|---:|
| 4 / 4 dB | 0.5 / 0,5 | 0.10565 / 0,10565 | 0.00621 / 0,00621 | 0.000088 / 0,000088 | 0.0 / 0,0 |
| 6 / 6 dB | 0.5 / 0,5 | 0.202328 / 0,202328 | 0.04779 / 0,04779 | 0.00621 / 0,00621 | 0.000429 / 0,000429 |
| 8 / 8 dB | 0.5 / 0,5 | 0.265986 / 0,265986 | 0.10565 / 0,10565 | 0.030396 / 0,030396 | 0.00621 / 0,00621 |
| 10 / 10 dB | 0.5 / 0,5 | 0.308538 / 0,308538 | 0.158655 / 0,158655 | 0.066807 / 0,066807 | 0.02275 / 0,02275 |

| Assumed sigma / Sigma assumido | Margin for 90% of locations / Margem para 90% dos lugares | 95% / 95% | 99% / 99% | 99.9% / 99,9% |
|---:|---:|---:|---:|---:|
| 4 / 4 dB | 5.1262 / 5,1262 dB | 6.5794 / 6,5794 dB | 9.3054 / 9,3054 dB | 12.3609 / 12,3609 dB |
| 6 / 6 dB | 7.6893 / 7,6893 dB | 9.8691 / 9,8691 dB | 13.9581 / 13,9581 dB | 18.5414 / 18,5414 dB |
| 8 / 8 dB | 10.2524 / 10,2524 dB | 13.1588 / 13,1588 dB | 18.6108 / 18,6108 dB | 24.7219 / 24,7219 dB |
| 10 / 10 dB | 12.8155 / 12,8155 dB | 16.4485 / 16,4485 dB | 23.2635 / 23,2635 dB | 30.9023 / 30,9023 dB |

Reading: the same assumed 10 dB margin leaves unserved about 0.62% of locations at sigma 4 dB but about 10.56% at sigma 8 dB and about 15.87% at sigma 10 dB, so one map is a different promise in each stratum, and a median edge is 50% location availability everywhere. Serving 99% of locations costs about 9.31 dB at sigma 4 dB and about 18.61 dB at sigma 8 dB, and margin is bought with range — that 18.61 dB shrinks usable radius to about 11.7% at path-loss exponent 2 and about 29.3% at 3.5 (worst assumed sigma 10 dB: 23.2635 dB for 99%, radius factors 0.0687 and 0.2164). Consequences for the plan: each layer declares per stratum the measured shadowing sigma and its spatial correlation — transmitters seen through the same building or body shadow together, so redundancy across directions helps only as far as the shadows differ — plus the margin carried and the location percentile of its coverage claim; no coverage figure is published at the median.

Leitura: a mesma margem assumida de 10 dB deixa sem atendimento cerca de 0,62% dos lugares a sigma 4 dB, mas cerca de 10,56% a sigma 8 dB e cerca de 15,87% a sigma 10 dB, logo um mesmo mapa é promessa diferente em cada estrato, e borda na mediana é disponibilidade de 50% dos lugares em toda parte. Atender 99% dos lugares custa cerca de 9,31 dB a sigma 4 dB e cerca de 18,61 dB a sigma 8 dB, e margem se compra com alcance — esses 18,61 dB encolhem o raio utilizável a cerca de 11,7% com expoente de perda de trajeto 2 e a cerca de 29,3% com 3,5 (pior sigma assumido, 10 dB: 23,2635 dB para 99%, fatores de raio 0,0687 e 0,2164). Consequências para o plano: cada camada declara por estrato o sigma de sombreamento medido e sua correlação espacial — transmissores vistos através do mesmo prédio ou corpo sombreiam juntos, logo redundância entre direções ajuda só até onde as sombras diferem — mais a margem carregada e o percentil de lugares da alegação de cobertura; nenhum número de cobertura é publicado na mediana.

## Carrier-phase ambiguity: millimetre noise, unknown integer / Ambiguidade de fase da portadora: ruído de milímetros, inteiro desconhecido

Exact arithmetic under stated assumptions, not a measurement. Phase measures range modulo one wavelength, so small phase noise is small range noise only inside a cycle whose whole-cycle count is unknown; rounding that integer from a code estimate, beating two frequencies to a longer synthetic wavelength, and losing the integer to a cycle slip or a tracking gap are priced below. Frequencies, noises, sigmas and rates are stated sensitivity assumptions, not a claim about any band, receiver or site.

Aritmética exata sob premissas declaradas, não medição. A fase mede alcance módulo um comprimento de onda, logo ruído pequeno de fase é ruído pequeno de alcance só dentro de um ciclo cuja contagem de ciclos inteiros é desconhecida; arredondar esse inteiro a partir de uma estimativa de código, bater duas frequências num comprimento de onda sintético mais longo e perder o inteiro num salto de ciclo ou numa interrupção de rastreio têm preço abaixo. Frequências, ruídos, sigmas e taxas são premissas declaradas de sensibilidade, não afirmação sobre faixa, receptor ou sítio algum.

| Assumed frequency / Frequência assumida | Wavelength / Comprimento de onda | Range noise at assumed 10° phase noise / Ruído de alcance com ruído de fase assumido de 10° | Max code sigma for 3-sigma rounding / Sigma máximo de código para arredondamento a 3 sigmas | Rounding success, code sigma 0.1 m / Acerto do arredondamento, sigma de código 0,1 m | 1 m / 1 m | 3 m / 3 m |
|---:|---:|---:|---:|---:|---:|---:|
| 0.1 / 0,1 MHz | 2997.9246 / 2.997,9246 m | 83.275683 / 83,275683 m | 499.6541 / 499,6541 m | 1.0 / 1,0 | 1.0 / 1,0 | 1.0 / 1,0 |
| 700 / 700 MHz | 0.4283 / 0,4283 m | 0.011897 / 0,011897 m | 0.0714 / 0,0714 m | 0.9678 / 0,9678 | 0.1696 / 0,1696 | 0.0569 / 0,0569 |
| 900 / 900 MHz | 0.3331 / 0,3331 m | 0.009253 / 0,009253 m | 0.0555 / 0,0555 m | 0.90419 / 0,90419 | 0.132277 / 0,132277 | 0.044274 / 0,044274 |
| 1800 / 1.800 MHz | 0.1666 / 0,1666 m | 0.004626 / 0,004626 m | 0.0278 / 0,0278 m | 0.5950 / 0,5950 | 0.0664 / 0,0664 | 0.0222 / 0,0222 |
| 3500 / 3.500 MHz | 0.0857 / 0,0857 m | 0.002379 / 0,002379 m | 0.0143 / 0,0143 m | 0.3315 / 0,3315 | 0.0342 / 0,0342 | 0.0114 / 0,0114 |

| Assumed frequency separation / Separação de frequências assumida | Synthetic wavelength / Comprimento de onda sintético | Max code sigma for 3-sigma rounding / Sigma máximo de código para arredondamento a 3 sigmas |
|---:|---:|---:|
| 10 / 10 MHz | 29.9792 / 29,9792 m | 4.9965 / 4,9965 m |
| 50 / 50 MHz | 5.9958 / 5,9958 m | 0.9993 / 0,9993 m |
| 100 / 100 MHz | 2.9979 / 2,9979 m | 0.4997 / 0,4997 m |
| 900 / 900 MHz | 0.3331 / 0,3331 m | 0.0555 / 0,0555 m |

Reading: at an assumed 900 MHz the phase observable is precise to about 9.25 mm at assumed 10° noise and ambiguous every 0.3331 m, and the code estimate that must choose the cycle succeeds only about 13.23% of the time at an assumed sigma of 1 m — so single-epoch, single-frequency phase cannot deliver its noise floor as absolute position, and any centimetre claim must name the procedure that resolves the integer (multi-frequency beat, about 29.98 m synthetic wavelength at an assumed 10 MHz separation; motion and geometry change over epochs; known-point initialization) plus its time to fix. The same wavelength is the failure step: one undetected cycle slip moves range by 0.3331 m at 900 MHz and by 2,997.92 m at 0.1 MHz, a tracking gap longer than about 0.1666 s at assumed velocity uncertainty 1 m/s loses the integer outright, and an assumed slip rate of 0.1 per hour means at least one slip in 24 h with probability about 90.93%, so slip detection/repair and loss-of-lock behaviour are part of the accuracy claim, not receiver trivia. Consequences for the plan: each layer declares whether phase is used and, per stratum, the ambiguity-resolution method, time to fix, slip handling and post-lock-loss behaviour; phase noise quoted without the integer is not an accuracy figure.

Leitura: a 900 MHz assumidos, o observável de fase é preciso a cerca de 9,25 mm com ruído assumido de 10° e ambíguo a cada 0,3331 m, e a estimativa de código que precisa escolher o ciclo acerta só cerca de 13,23% das vezes com sigma assumido de 1 m — logo fase de uma época e uma frequência não entrega seu piso de ruído como posição absoluta, e qualquer alegação de centímetros precisa nomear o procedimento que resolve o inteiro (batimento multifrequência, comprimento de onda sintético de cerca de 29,98 m com separação assumida de 10 MHz; movimento e mudança de geometria entre épocas; inicialização em ponto conhecido), mais seu tempo até fixar. O mesmo comprimento de onda é o passo da falha: um salto de ciclo não detectado desloca o alcance de 0,3331 m a 900 MHz e de 2.997,92 m a 0,1 MHz, interrupção de rastreio maior que cerca de 0,1666 s com incerteza de velocidade assumida de 1 m/s perde o inteiro de vez, e taxa de saltos assumida de 0,1 por hora significa pelo menos um salto em 24 h com probabilidade de cerca de 90,93%, logo detecção/reparo de saltos e comportamento após perda de trava fazem parte da alegação de precisão, não são detalhe de receptor. Consequências para o plano: cada camada declara se usa fase e, por estrato, o método de resolução de ambiguidade, o tempo até fixar, o tratamento de saltos e o comportamento após perda de trava; ruído de fase citado sem o inteiro não é número de precisão.

## Hardware internal delay: late before it leaves / Atraso interno de hardware: atrasado antes de sair

Exact arithmetic under stated assumptions, not a measurement. Cable, filters and electronics delay the signal between the timestamp's reference plane and the antenna; at an assumed cable velocity factor of 0.66 each cable metre is about 5.05 ns and about 1.52 m of equivalent one-way range. What bends position is the delay difference between transmitters — a delay common to all is absorbed by the receiver clock estimate and corrupts the timing output instead — and maintenance swaps and temperature move a unit's delay without touching the radiated signal. Lengths, velocity factor, allocations, delay changes, base delays, temperature coefficients and swing are stated sensitivity assumptions, not a claim about any cable, unit or site.

Aritmética exata sob premissas declaradas, não medição. Cabo, filtros e eletrônica atrasam o sinal entre o plano de referência do carimbo de tempo e a antena; com fator de velocidade de cabo assumido de 0,66, cada metro de cabo é cerca de 5,05 ns e cerca de 1,52 m de alcance equivalente de ida. O que entorta a posição é a diferença de atraso entre transmissores — atraso comum a todos é absorvido pela estimativa de relógio do receptor e corrompe a saída de tempo —, e trocas de manutenção e temperatura movem o atraso de uma unidade sem tocar no sinal irradiado. Comprimentos, fator de velocidade, alocações, mudanças de atraso, atrasos-base, coeficientes de temperatura e oscilação são premissas declaradas de sensibilidade, não afirmação sobre cabo, unidade ou sítio algum.

| Assumed cable length / Comprimento de cabo assumido | Delay / Atraso | Equivalent range / Alcance equivalente | Assumed range allocation / Alocação de alcance assumida | Max delay error / Erro máximo de atraso | Max cable-length knowledge error / Erro máximo de conhecimento do comprimento |
|---:|---:|---:|---:|---:|---:|
| 0.1 / 0,1 m | 0.5054 / 0,5054 ns | 0.1515 / 0,1515 m | 0.1 / 0,1 m | 0.3336 / 0,3336 ns | 0.066 / 0,066 m |
| 1 / 1 m | 5.054 / 5,054 ns | 1.5152 / 1,5152 m | 1 / 1 m | 3.3356 / 3,3356 ns | 0.66 / 0,66 m |
| 10 / 10 m | 50.54 / 50,54 ns | 15.1515 / 15,1515 m | 3 / 3 m | 10.0069 / 10,0069 ns | 1.98 / 1,98 m |
| 30 / 30 m | 151.62 / 151,62 ns | 45.4545 / 45,4545 m | 10 / 10 m | 33.3564 / 33,3564 ns | 6.6 / 6,6 m |
| 100 / 100 m | 505.4001 / 505,4001 ns | 151.5152 / 151,5152 m | 30 / 30 m | 100.0692 / 100,0692 ns | 19.8 / 19,8 m |

| Assumed delay change on swap / Mudança de atraso assumida na troca | Pseudorange step / Passo de pseudodistância | Assumed base delay / Atraso-base assumido | Drift at assumed 50 ppm/K over assumed 40 K / Deriva a 50 ppm/K assumidos em 40 K assumidos | Drift at assumed 200 ppm/K / Deriva a 200 ppm/K assumidos |
|---:|---:|---:|---:|---:|
| 1 / 1 ns | 0.2998 / 0,2998 m | 50 / 50 ns | 0.1 ns = 0.03 / 0,03 m | 0.4 ns = 0.1199 / 0,1199 m |
| 5 / 5 ns | 1.499 / 1,499 m | 150 / 150 ns | 0.3 ns = 0.0899 / 0,0899 m | 1.2 ns = 0.3598 / 0,3598 m |
| 10 / 10 ns | 2.9979 / 2,9979 m | 1000 / 1.000 ns | 2.0 ns = 0.5996 / 0,5996 m | 8.0 ns = 2.3983 / 2,3983 m |
| 50 / 50 ns | 14.9896 / 14,9896 m | — | — | — |
| 100 / 100 ns | 29.9792 / 29,9792 m | — | — | — |

Reading: an assumed uncalibrated 30 m tower cable at assumed velocity factor 0.66 is about 151.62 ns, about 45.45 m of pseudorange — larger than the whole 30 m urban target if it differs between transmitters, while a 1 m cable-length difference between two sites is already about 1.52 m and 10 cm about 0.15 m, so cable lengths are positioning data, not installation trivia. The budget inverts tightly: a 1 m allocation tolerates only about 0.66 m of cable-length knowledge error (about 3.34 ns) and a 0.1 m allocation about 6.6 cm, which means precise layers need measured, per-serial-number delay calibration against a declared reference plane, not nominal datasheet values. The failure modes are silent: a maintenance swap changing one unit's delay by an assumed 10 ns steps its pseudorange about 3.00 m (50 ns: about 14.99 m) with the radiated signal unchanged, and an assumed 1,000 ns electronics delay at an assumed 200 ppm/K over an assumed 40 K swing drifts about 8.00 ns, about 2.40 m, between a cold morning and a hot afternoon. Consequences for the plan: each layer calibrates end-to-end internal delay per transmitter and receiver class over its operating temperature range, records it per serial number, recalibrates after any hardware or cable swap, and declares the reference plane its timestamps refer to; accuracy quoted from the radiated signal alone is arithmetic missing its first metres.

Leitura: cabo de torre assumido de 30 m sem calibração, a fator de velocidade assumido de 0,66, é cerca de 151,62 ns, cerca de 45,45 m de pseudodistância — mais que a meta urbana inteira de 30 m se diferir entre transmissores —, enquanto diferença de 1 m de cabo entre dois sítios já é cerca de 1,52 m e 10 cm cerca de 0,15 m, logo comprimento de cabo é dado de posicionamento, não detalhe de instalação. O orçamento inverte apertado: alocação de 1 m tolera só cerca de 0,66 m de erro de conhecimento do comprimento (cerca de 3,34 ns) e alocação de 0,1 m cerca de 6,6 cm, ou seja, camadas precisas precisam de calibração de atraso medida, por número de série, contra plano de referência declarado, não valor nominal de folha de dados. Os modos de falha são silenciosos: troca de manutenção que muda o atraso de uma unidade em 10 ns assumidos desloca sua pseudodistância em cerca de 3,00 m (50 ns: cerca de 14,99 m) com o sinal irradiado igual, e atraso de eletrônica assumido de 1.000 ns a coeficiente assumido de 200 ppm/K numa oscilação assumida de 40 K deriva cerca de 8,00 ns, cerca de 2,40 m, entre manhã fria e tarde quente. Consequências para o plano: cada camada calibra o atraso interno de ponta a ponta por transmissor e classe de receptor na faixa de temperatura de operação, registra por número de série, recalibra após qualquer troca de hardware ou cabo e declara o plano de referência dos seus carimbos; precisão citada só do sinal irradiado é aritmética faltando os primeiros metros.

## Sampling-clock jitter: the ceiling falls with the carrier / Jitter do relógio de amostragem: o teto cai com a portadora

Exact arithmetic under stated assumptions, not a measurement. Random error t_j (rms) in the instant a converter samples a sinusoid of frequency f caps achievable SNR at −20·log10(2π·f·t_j), whatever the converter's nominal resolution: the voltage error is the signal's slope times the timing error, so the ceiling falls 20 dB per decade of input frequency and per decade of jitter. Frequencies, jitters, targets and the assumed 40 dB thermal SNR are stated sensitivity assumptions, not a claim about any receiver or clock.

Aritmética exata sob premissas declaradas, não medição. Erro aleatório t_j (rms) no instante em que um conversor amostra uma senoide de frequência f limita o SNR alcançável a −20·log10(2π·f·t_j), qualquer que seja a resolução nominal do conversor: o erro de tensão é a inclinação do sinal vezes o erro de tempo, logo o teto cai 20 dB por década de frequência de entrada e por década de jitter. Frequências, jitters, metas e o SNR térmico assumido de 40 dB são premissas declaradas de sensibilidade, não afirmação sobre receptor ou relógio algum.

| Assumed input frequency / Frequência de entrada assumida | SNR ceiling at assumed 0.1 ps / Teto de SNR a 0,1 ps assumidos | At assumed 1 ps / A 1 ps assumido | At assumed 10 ps / A 10 ps assumidos | At assumed 100 ps / A 100 ps assumidos | Max jitter for 50 dB ceiling / Jitter máximo para teto de 50 dB |
|---:|---:|---:|---:|---:|---:|
| 0.1 / 0,1 MHz | 144.0364 / 144,0364 dB | 124.0364 / 124,0364 dB | 104.0364 / 104,0364 dB | 84.0364 / 84,0364 dB | 5,032.9212 / 5.032,9212 ps |
| 10 / 10 MHz | 104.0364 / 104,0364 dB | 84.0364 / 84,0364 dB | 64.0364 / 64,0364 dB | 44.0364 / 44,0364 dB | 50.3292 / 50,3292 ps |
| 100 / 100 MHz | 84.0364 / 84,0364 dB | 64.0364 / 64,0364 dB | 44.0364 / 44,0364 dB | 24.0364 / 24,0364 dB | 5.0329 / 5,0329 ps |
| 900 / 900 MHz | 64.9516 / 64,9516 dB | 44.9516 / 44,9516 dB | 24.9516 / 24,9516 dB | 4.9516 / 4,9516 dB | 0.5592 / 0,5592 ps |
| 1800 / 1.800 MHz | 58.931 / 58,931 dB | 38.931 / 38,931 dB | 18.931 / 18,931 dB | −1.069 / −1,069 dB | 0.2796 / 0,2796 ps |
| 3500 / 3.500 MHz | 53.155 / 53,155 dB | 33.155 / 33,155 dB | 13.155 / 13,155 dB | −6.845 / −6,845 dB | 0.1438 / 0,1438 ps |

Reading: the same assumed 1 ps rms clock is a non-issue at an assumed 10 MHz intermediate frequency (about 84.04 dB ceiling) and the binding limit sampling an assumed 900 MHz carrier directly (about 44.95 dB) or an assumed 3,500 MHz one (about 33.16 dB); an assumed 10 ps at 900 MHz leaves about 24.95 dB, about 3.85 effective bits, however many bits the converter advertises. Inverting, a 50 dB ceiling allows at most about 0.559 ps at 900 MHz and about 0.144 ps at 3,500 MHz but about 50.33 ps at 10 MHz, so the intermediate-frequency versus direct-RF choice moves the clock requirement by about the frequency ratio — about 90x between 10 and 900 MHz — and is a positioning-accuracy decision, not only a radio-architecture one. The ceiling adds in power with thermal noise: against an assumed 40 dB thermal SNR, a 35 dB jitter ceiling leaves about 33.81 dB total (about 6.19 dB lost) and a 45 dB ceiling about 38.81 dB (about 1.19 dB lost), so jitter must sit well above the thermal SNR before it stops costing decibels. The direct range effect is tiny by comparison — c·t_j is about 0.03 m even at an assumed 100 ps — so this term harms through SNR and phase, not through the timestamp. Consequences for the plan: each layer declares the frequency actually presented to the converter, the sampling clock's rms jitter over a stated integration bandwidth, and measured SNR/effective bits at the operating input frequency, budgeted against thermal noise; converter resolution quoted at a low test frequency does not transfer to a carrier sampled directly.

Leitura: o mesmo relógio assumido de 1 ps rms é irrelevante numa frequência intermediária assumida de 10 MHz (teto de cerca de 84,04 dB) e é o limite que aperta amostrando direto uma portadora assumida de 900 MHz (cerca de 44,95 dB) ou de 3.500 MHz assumidos (cerca de 33,16 dB); 10 ps assumidos a 900 MHz deixam cerca de 24,95 dB, cerca de 3,85 bits efetivos, anuncie o conversor quantos bits anunciar. Invertendo, teto de 50 dB admite no máximo cerca de 0,559 ps a 900 MHz e cerca de 0,144 ps a 3.500 MHz, mas cerca de 50,33 ps a 10 MHz, logo a escolha entre frequência intermediária e RF direto muda a exigência do relógio por cerca da razão de frequências — cerca de 90 vezes entre 10 e 900 MHz — e é decisão de precisão de posicionamento, não só de arquitetura de rádio. O teto soma em potência com o ruído térmico: contra SNR térmico assumido de 40 dB, teto de jitter de 35 dB deixa cerca de 33,81 dB no total (cerca de 6,19 dB perdidos) e teto de 45 dB deixa cerca de 38,81 dB (cerca de 1,19 dB perdido), logo o jitter precisa ficar bem acima do SNR térmico para parar de custar decibéis. O efeito direto em distância é pequeno em comparação — c·t_j é cerca de 0,03 m mesmo com 100 ps assumidos —, ou seja, esse termo prejudica pelo SNR e pela fase, não pelo carimbo de tempo. Consequências para o plano: cada camada declara a frequência efetivamente apresentada ao conversor, o jitter rms do relógio de amostragem numa largura de integração declarada e o SNR/bits efetivos medidos na frequência de operação, orçados contra o ruído térmico; resolução de conversor citada em frequência de teste baixa não se transfere para portadora amostrada direto.

## Cold-start acquisition search: code phase x frequency / Busca de aquisição a frio: fase de código x frequência

Exact arithmetic under stated assumptions, not a measurement. Before tracking, a receiver must find the signal in code phase and in frequency (Doppler plus oscillator error): cells = code bins x frequency bins, search time = cells x dwell / parallelism. Assumed code of 1,023 chips searched every assumed 0.5 chip (2,046 code bins), assumed bin width 1/(2*dwell), assumed 1 ms dwell unless stated; uncertainties, correlator counts, oscillator errors and false-alarm rates are stated sensitivity assumptions, not a claim about any receiver or signal.

Aritmética exata sob premissas declaradas, não medição. Antes de rastrear, o receptor precisa achar o sinal em fase de código e em frequência (Doppler mais erro do oscilador): células = faixas de código x faixas de frequência, tempo de busca = células x permanência / paralelismo. Código assumido de 1.023 chips buscado a cada 0,5 chip assumidos (2.046 faixas de código), largura de faixa assumida 1/(2·permanência), permanência assumida de 1 ms salvo indicação; incertezas, correlatores, erros de oscilador e taxas de alarme falso são premissas declaradas de sensibilidade, não afirmação sobre receptor ou sinal algum.

| Assumed frequency uncertainty / Incerteza de frequência assumida | Frequency bins / Faixas de frequência | Search cells / Células de busca | Serial worst case / Serial no pior caso | Serial mean / Serial na média | Assumed 100 correlators / 100 correlatores assumidos | Correlators for 1 s / Correlatores para 1 s |
|---:|---:|---:|---:|---:|---:|---:|
| ±10,000 / ±10.000 Hz | 41 | 83,886 / 83.886 | 83.886 / 83,886 s | 41.943 / 41,943 s | 0.8389 / 0,8389 s | 84 |
| ±5,000 / ±5.000 Hz | 21 | 42,966 / 42.966 | 42.966 / 42,966 s | 21.483 / 21,483 s | 0.4297 / 0,4297 s | 43 |
| ±1,000 / ±1.000 Hz | 5 | 10,230 / 10.230 | 10.23 / 10,23 s | 5.115 / 5,115 s | 0.1023 / 0,1023 s | 11 |
| ±100 / ±100 Hz | 2 | 4,092 / 4.092 | 4.092 / 4,092 s | 2.046 / 2,046 s | 0.0409 / 0,0409 s | 5 |

Reading: at an assumed +-10 kHz uncertainty the search is 83,886 cells -- about 83.89 s serial worst case, about 41.94 s mean, about 0.84 s with an assumed 100 parallel correlators -- so a 1 s cold-start search budget needs at least 84 correlators under these assumptions, and assistance to an assumed +-100 Hz still leaves 4,092 cells and about 4.09 s serial because code phase binds once frequency is known. The oscillator alone can recreate the wide search: at an assumed 900 MHz carrier, an assumed 1 ppm is 900 Hz, 10 ppm is 9,000 Hz and 20 ppm 18,000 Hz before any Doppler. Longer dwell bills quadratically under the assumed bin rule: an assumed 10 ms dwell at +-10 kHz narrows bins to 50 Hz, giving 820,446 cells and about 8,204 s serial, about 98x the 1 ms case, which is why weak-signal acquisition needs parallelism or assistance rather than patience. The cell count also taxes false alarms: at an assumed 1e-4 per cell, 83,886 cells expect about 8.39 false alarms per search (about 0.084 even at 1e-6), so thresholds and verification dwells are budgeted against the whole space. Consequences for the plan: each layer declares cold-start search space, assumed assistance, parallel capacity, time to first fix worst case and mean without assistance, and false-alarm/verification budget; tracking accuracy without its acquisition bill assumes the receiver was already locked when the crisis started.

Leitura: com incerteza assumida de ±10 kHz a busca tem 83.886 células — cerca de 83,89 s serial no pior caso, cerca de 41,94 s na média, cerca de 0,84 s com 100 correlatores paralelos assumidos —, logo orçamento de busca a frio de 1 s exige pelo menos 84 correlatores nessas premissas, e assistência até ±100 Hz assumidos ainda deixa 4.092 células e cerca de 4,09 s serial porque, conhecida a frequência, quem manda é a fase de código. O oscilador sozinho recria a busca larga: numa portadora assumida de 900 MHz, 1 ppm assumido são 900 Hz, 10 ppm são 9.000 Hz e 20 ppm, 18.000 Hz, antes de qualquer Doppler. Permanência maior cobra ao quadrado pela regra assumida de faixas: permanência assumida de 10 ms a ±10 kHz estreita as faixas para 50 Hz, dando 820.446 células e cerca de 8.204 s serial, cerca de 98 vezes o caso de 1 ms, por isso aquisição de sinal fraco pede paralelismo ou assistência, não paciência. A contagem de células também cobra em alarmes falsos: a 1e-4 assumido por célula, 83.886 células esperam cerca de 8,39 alarmes falsos por busca (cerca de 0,084 mesmo a 1e-6), logo limiares e permanências de verificação se orçam contra o espaço inteiro. Consequências para o plano: cada camada declara espaço de busca a frio, assistência presumida, capacidade paralela, tempo até a primeira posição no pior caso e na média sem assistência e orçamento de alarme falso/verificação; precisão de rastreamento sem a conta de aquisição presume receptor já travado quando a crise começou.

## Code-tracking loop jitter: spacing, loop bandwidth and squaring loss / Jitter do laço de rastreio de código: espaçamento, largura do laço e perda por quadratura

Exact arithmetic under a stated discriminator model, not a measurement. Early-late code-tracking thermal jitter in chips is modelled as sqrt(B_L*d/(2*C/N0)) coherent, times sqrt(1 + 2/((2-d)*T*C/N0)) noncoherent, with B_L loop noise bandwidth, d early-late spacing in chips, T predetection integration and metres from chip length c/chip-rate. Assumed chip rate 1.023 Mchip/s (chip 293.0523 m) and assumed B_L 1 Hz unless stated; chip rates, C/N0 values, bandwidths, spacings, integrations and allocations are stated sensitivity assumptions, not a claim about any signal or receiver.

Aritmética exata sob modelo de discriminador declarado, não medição. O jitter térmico do rastreio de código precoce-tardio em chips é modelado como √(B_L·d/(2·C/N0)) no caso coerente, vezes √(1 + 2/((2−d)·T·C/N0)) no não coerente, com B_L a largura de banda de ruído do laço, d o espaçamento precoce-tardio em chips, T a integração pré-detecção e metros pelo comprimento do chip c/taxa. Taxa assumida de 1,023 Mchip/s (chip de 293,0523 m) e B_L assumida de 1 Hz salvo indicação; taxas, valores de C/N0, larguras, espaçamentos, integrações e alocações são premissas declaradas de sensibilidade, não afirmação sobre sinal ou receptor algum.

| Assumed C/N0 / C/N0 assumido | Assumed spacing / Espaçamento assumido | Coherent jitter / Jitter coerente | Noncoherent, assumed T 1 ms / Não coerente, T assumido de 1 ms | Noncoherent, assumed T 20 ms / Não coerente, T assumido de 20 ms |
|---:|---:|---:|---:|---:|
| 25 dB-Hz | 1 chip | 11.6528 / 11,6528 m | 31.537 / 31,537 m | 13.3689 / 13,3689 m |
| 25 dB-Hz | 0.5 / 0,5 chip | 8.2398 / 8,2398 m | 18.8191 / 18,8191 m | 9.0668 / 9,0668 m |
| 25 dB-Hz | 0.1 / 0,1 chip | 3.6849 / 3,6849 m | 7.6667 / 7,6667 m | 3.9798 / 3,9798 m |
| 35 dB-Hz | 1 chip | 3.6849 / 3,6849 m | 4.7082 / 4,7082 m | 3.7427 / 3,7427 m |
| 35 dB-Hz | 0.5 / 0,5 chip | 2.6056 / 2,6056 m | 3.1068 / 3,1068 m | 2.633 / 2,633 m |
| 35 dB-Hz | 0.1 / 0,1 chip | 1.1653 / 1,1653 m | 1.3453 / 1,3453 m | 1.1749 / 1,1749 m |
| 45 dB-Hz | 1 chip | 1.1653 / 1,1653 m | 1.2016 / 1,2016 m | 1.1671 / 1,1671 m |
| 45 dB-Hz | 0.5 / 0,5 chip | 0.824 / 0,824 m | 0.8412 / 0,8412 m | 0.8248 / 0,8248 m |
| 45 dB-Hz | 0.1 / 0,1 chip | 0.3685 / 0,3685 m | 0.3746 / 0,3746 m | 0.3688 / 0,3688 m |

| Assumed range allocation / Alocação de distância assumida | Required C/N0, spacing 1, coherent / C/N0 exigido, espaçamento 1, coerente | Noncoherent T 1 ms / Não coerente T 1 ms | Required C/N0, spacing 0.1, coherent / C/N0 exigido, espaçamento 0,1, coerente | Noncoherent T 1 ms / Não coerente T 1 ms |
|---:|---:|---:|---:|---:|
| 1 m | 46.3286 / 46,3286 dB-Hz | 46.5181 / 46,5181 dB-Hz | 36.3286 / 36,3286 dB-Hz | 37.1336 / 37,1336 dB-Hz |
| 3 m | 36.7862 / 36,7862 dB-Hz | 37.9855 / 37,9855 dB-Hz | 26.7862 / 26,7862 dB-Hz | 29.9401 / 29,9401 dB-Hz |
| 10 m | 26.3286 / 26,3286 dB-Hz | 30.6668 / 30,6668 dB-Hz | 16.3286 / 16,3286 dB-Hz | 23.7135 / 23,7135 dB-Hz |

Reading: at the assumed 1.023 Mchip/s and B_L 1 Hz, coherent jitter at spacing 1 chip runs from about 11.65 m at assumed C/N0 25 dB-Hz to about 1.17 m at 45, and spacing 0.1 chip divides by about sqrt(10) -- about 1.17 m already at 35 dB-Hz -- but only if the front-end bandwidth preserves the sharper correlation peak, so narrow-correlator figures behind a narrow filter are promises without a signal. Noncoherent squaring loss bites exactly where the signal is weak: at assumed T 1 ms it multiplies jitter by about 2.71 at 25 dB-Hz (about 31.54 m at spacing 1) and about 1.28 at 35, while assumed T 20 ms brings the 25 dB-Hz factor to about 1.15, and long integration is not free under motion or data transitions. Loop bandwidth trades noise against dynamics: at assumed 35 dB-Hz, spacing 1 and T 1 ms, assumed B_L of 0.1/1/10 Hz gives about 1.49/4.71/14.89 m, so jitter without B_L, aiding and required dynamics means nothing. Inverting, a 1 m allocation needs about 46.52 dB-Hz noncoherent at spacing 1 and about 37.13 at spacing 0.1, a 10 m allocation about 30.67 and about 23.71 -- the noncoherent term, not the coherent formula (about 16.33 dB-Hz there), sets the weak-signal floor. Chip rate scales metres directly: an assumed 10.23 Mchip/s (chip about 29.31 m) divides every figure by ten at the same C/N0 (about 0.47 m in the 35 dB-Hz, spacing-1, T 1 ms case). Consequences for the plan: each layer declares discriminator type, spacing, front-end bandwidth, loop bandwidth and aiding, integration time and measured jitter against C/N0 per stratum.

Leitura: com 1,023 Mchip/s e B_L de 1 Hz assumidos, o jitter coerente com espaçamento de 1 chip vai de cerca de 11,65 m com C/N0 assumido de 25 dB-Hz a cerca de 1,17 m a 45, e espaçamento de 0,1 chip divide por cerca de √10 — cerca de 1,17 m já a 35 dB-Hz —, mas só se a largura de banda de entrada preservar o pico de correlação mais afiado, logo números de correlator estreito atrás de filtro estreito são promessas sem sinal. A perda por quadratura não coerente morde justamente no sinal fraco: com T assumido de 1 ms ela multiplica o jitter por cerca de 2,71 a 25 dB-Hz (cerca de 31,54 m com espaçamento de 1) e cerca de 1,28 a 35, enquanto T assumido de 20 ms traz o fator a 25 dB-Hz para cerca de 1,15, e integração longa não é grátis sob movimento ou transições de dados. A largura do laço troca ruído por dinâmica: a 35 dB-Hz assumidos, espaçamento de 1 e T de 1 ms, B_L assumidas de 0,1/1/10 Hz dão cerca de 1,49/4,71/14,89 m, logo jitter sem B_L, ajuda externa e dinâmica exigida não significa nada. Invertendo, alocação de 1 m pede cerca de 46,52 dB-Hz não coerente com espaçamento de 1 e cerca de 37,13 com 0,1, alocação de 10 m cerca de 30,67 e cerca de 23,71 — quem fixa o piso de sinal fraco é o termo não coerente, não a fórmula coerente (cerca de 16,33 dB-Hz ali). A taxa de chips escala os metros direto: 10,23 Mchip/s assumidos (chip de cerca de 29,31 m) dividem cada número por dez no mesmo C/N0 (cerca de 0,47 m no caso de 35 dB-Hz, espaçamento 1, T de 1 ms). Consequências para o plano: cada camada declara tipo de discriminador, espaçamento, largura de banda de entrada, largura do laço e ajuda externa, tempo de integração e jitter medido contra C/N0 por estrato.

## Code multipath envelope: short reflections no correlator resolves / Envelope de multipercurso de código: reflexões curtas que nenhum correlator resolve

Exact arithmetic under a stated ideal model, not a measurement: one direct ray plus one reflected ray of relative amplitude alpha and excess path delta, ideal triangular code correlation R(tau) = max(0, 1 - |tau|) in chips, early-late discriminator zero crossing nearest the direct ray. The reflection phase is unknown, so the envelope is the in-phase and out-of-phase bounds, not a typical value. Assumed chip rate 1.023 Mchip/s (chip 293.0523 m) in the first table; amplitudes, excess paths, rates and spacings are stated sensitivity assumptions, not a claim about any environment or receiver.

Aritmética exata sob modelo ideal declarado, não medição: um raio direto mais um raio refletido de amplitude relativa α e caminho excedente δ, correlação de código triangular ideal R(τ) = max(0, 1 − |τ|) em chips, zero do discriminador precoce-tardio mais próximo do raio direto. A fase da reflexão é desconhecida, logo o envelope são os limites em fase e em oposição de fase, não um valor típico. Taxa assumida de 1,023 Mchip/s (chip de 293,0523 m) na primeira tabela; amplitudes, excessos, taxas e espaçamentos são premissas declaradas de sensibilidade, não afirmação sobre ambiente ou receptor algum.

| Assumed alpha / α assumido | Assumed excess path / Excesso assumido | Spacing 1 chip, in phase / Espaçamento de 1 chip, em fase | Spacing 1, out of phase / Espaçamento de 1, em oposição | Spacing 0.1 chip envelope / Envelope com espaçamento de 0,1 chip |
|---:|---:|---:|---:|---:|
| 0.1 / 0,1 | 10 / 10 m | 0.9091 / 0,9091 m | -1.1111 / -1,1111 m | ±1.1111 / 1,1111 m |
| 0.1 / 0,1 | 30 / 30 m | 2.7273 / 2,7273 m | -3.3333 / -3,3333 m | ±1.4653 / 1,4653 m |
| 0.1 / 0,1 | 100 / 100 m | 9.0909 / 9,0909 m | -11.1111 / -11,1111 m | ±1.4653 / 1,4653 m |
| 0.1 / 0,1 | 300 / 300 m | 7.3462 / 7,3462 m | -6.6466 / -6,6466 m | ±0.4055 / 0,4055 m |
| 0.3 / 0,3 | 10 / 10 m | 2.3077 / 2,3077 m | -4.2857 / -4,2857 m | ±4.2857 / 4,2857 m |
| 0.3 / 0,3 | 30 / 30 m | 6.9231 / 6,9231 m | -12.8571 / -12,8571 m | ±4.3958 / 4,3958 m |
| 0.3 / 0,3 | 100 / 100 m | 23.0769 / 23,0769 m | -42.8571 / -42,8571 m | ±4.3958 / 4,3958 m |
| 0.3 / 0,3 | 300 / 300 m | 24.6315 / 24,6315 m | -18.2059 / -18,2059 m | ±1.3597 / 1,3597 m |
| 0.5 / 0,5 | 10 / 10 m | 3.3333 / 3,3333 m | -10 / -10 m | ±7.3263 / 7,3263 m |
| 0.5 / 0,5 | 30 / 30 m | 10 / 10 m | -30 / -30 m | ±7.3263 / 7,3263 m |
| 0.5 / 0,5 | 100 / 100 m | 33.3333 / 33,3333 m | -67.9157 / -67,9157 m | ±7.3263 / 7,3263 m |
| 0.5 / 0,5 | 300 / 300 m | 46.5261 / 46,5261 m | -27.9157 / -27,9157 m | ±2.5683 / 2,5683 m |

| Assumed chip rate / Taxa assumida | Assumed alpha / α assumido | Assumed excess / Excesso assumido | Spacing 1, in/out of phase / Espaçamento de 1, em fase/oposição | Spacing 0.1 envelope / Envelope com 0,1 |
|---:|---:|---:|---:|---:|
| 10.23 / 10,23 Mchip/s | 0.5 / 0,5 | 10 / 10 m | 3.3333 / 3,3333 / -6.7916 / -6,7916 m | ±0.7326 / 0,7326 m |
| 10.23 / 10,23 Mchip/s | 0.5 / 0,5 | 30 / 30 m | 4.6526 / 4,6526 / -2.7916 / -2,7916 m | ±0.2568 / 0,2568 m |
| 10.23 / 10,23 Mchip/s | 0.5 / 0,5 | 100 / 100 m | 0 / 0 / 0 / 0 m | ±0 / 0 m |
| 10.23 / 10,23 Mchip/s | 0.5 / 0,5 | 300 / 300 m | 0 / 0 / 0 / 0 m | ±0 / 0 m |

Reading: a reflection much shorter than the correlator spacing cannot be resolved by spacing or chip rate -- the error tends to alpha/(1+alpha)*delta in phase and -alpha/(1-alpha)*delta out of phase, so an assumed alpha 0.5 reflection with an assumed 10 m excess at spacing 1 chip and 1.023 Mchip/s already bounds the error between about +3.33 m and -10 m, and at assumed alpha 0.3 the about 4.29 m envelope is identical at spacing 1 and 0.1 chip. Once the excess exceeds the spacing, a narrow correlator caps the error near alpha*d/2 chips: assumed alpha 0.5 and 100 m excess give about +33.33/-67.92 m at spacing 1 and about +/-7.33 m at spacing 0.1 (assumed alpha 0.3: about +23.08/-42.86 m against about +/-4.40 m). A faster code resolves longer reflections outright: at an assumed 10.23 Mchip/s (chip about 29.31 m) an assumed 100 m excess lies beyond the ideal correlation support and the modelled error is zero -- an artefact boundary of the triangular idealisation, since real front-end filtering rounds the peak and leaves sidelobes, and that reflection then belongs to the separate NLOS/long-bias treatment, not to "no multipath"; an assumed 10 m excess at alpha 0.5 still gives about +3.33/-6.79 m at spacing 1 and about +/-0.73 m at spacing 0.1. Consequences for the plan: each layer declares its multipath envelope against excess path and reflection strength per stratum, the discriminator and front-end bandwidth behind it, and measured error in reflective strata, because thermal jitter alone understates urban code error exactly where reflections are short and strong.

Leitura: reflexão muito mais curta que o espaçamento do correlator não se resolve com espaçamento nem taxa de chips — o erro tende a α/(1+α)·δ em fase e −α/(1−α)·δ em oposição, logo reflexão com α assumido de 0,5 e excesso assumido de 10 m, espaçamento de 1 chip a 1,023 Mchip/s, já limita o erro entre cerca de +3,33 m e −10 m, e com α assumido de 0,3 o envelope de cerca de 4,29 m é idêntico com espaçamento de 1 e de 0,1 chip. Excesso maior que o espaçamento, o correlator estreito limita o erro perto de α·d/2 chips: α assumido de 0,5 e excesso de 100 m dão cerca de +33,33/−67,92 m com espaçamento de 1 e cerca de ±7,33 m com 0,1 (α assumido de 0,3: cerca de +23,08/−42,86 m contra cerca de ±4,40 m). Código mais rápido resolve reflexões mais longas de vez: a 10,23 Mchip/s assumidos (chip de cerca de 29,31 m), excesso assumido de 100 m cai fora do suporte triangular ideal e o erro modelado é zero — fronteira da idealização triangular, pois filtro real arredonda o pico e deixa lóbulos, e essa reflexão passa ao tratamento separado de viés longo/NLOS, não a "sem multipercurso"; excesso assumido de 10 m com α de 0,5 ainda dá cerca de +3,33/−6,79 m com espaçamento de 1 e cerca de ±0,73 m com 0,1. Consequências para o plano: cada camada declara o envelope de multipercurso contra caminho excedente e força da reflexão por estrato, discriminador e largura de banda de entrada por trás dele, e erro medido em estratos reflexivos, porque jitter térmico sozinho subestima o erro de código urbano justamente onde as reflexões são curtas e fortes.

## Converter quantization loss: bits and gain-control error / Perda de quantização do conversor: bits e erro de controle de ganho

Exact arithmetic under a stated model, not a measurement: noise-dominated Gaussian input, optimal Lloyd-Max quantizer with 2**bits levels found by Lloyd iteration for unit input variance (every loss is a lower bound; a uniform-step converter loses slightly more), detection efficiency eta = E[x*Q(x)]**2/(E[x**2]*E[Q(x)**2]), C/N0 loss -10*log10(eta) dB, coherent jitter scaled by 1/sqrt(eta) under the tracking-loop model above. Assumed chip rate 1.023 Mchip/s (chip 293.0523 m), spacing 1 chip and loop bandwidth 1 Hz in the jitter columns; bits, gain factors and C/N0 values are stated sensitivity assumptions, not a claim about any handset or receiver.

Aritmética exata sob modelo declarado, não medição: entrada gaussiana dominada por ruído, quantizador ótimo de Lloyd-Max com 2**bits níveis achado por iteração de Lloyd para variância de entrada unitária (cada perda é limite inferior; conversor de passo uniforme perde um pouco mais), eficiência de detecção η = E[x·Q(x)]²/(E[x²]·E[Q(x)²]), perda de C/N0 de −10·log10(η) dB, jitter coerente escalado por 1/√η sob o modelo de laço acima. Taxa assumida de 1,023 Mchip/s (chip de 293,0523 m), espaçamento de 1 chip e largura do laço de 1 Hz nas colunas de jitter; bits, fatores de ganho e valores de C/N0 são premissas declaradas de sensibilidade, não afirmação sobre aparelho ou receptor algum.

| Assumed bits / Bits assumidos | Efficiency / Eficiência | C/N0 loss / Perda de C/N0 | Jitter multiplier / Multiplicador de jitter | Jitter at assumed C/N0 25 dB-Hz / Jitter com C/N0 assumido de 25 dB-Hz | Jitter at assumed 35 dB-Hz / Jitter com 35 dB-Hz assumidos |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.63662 / 0,63662 | 1.9612 / 1,9612 dB | 1.2533 / 1,2533 | 14.6046 / 14,6046 m | 4.6184 / 4,6184 m |
| 2 | 0.882518 / 0,882518 | 0.5428 / 0,5428 dB | 1.0645 / 1,0645 | 12.4042 / 12,4042 m | 3.9225 / 3,9225 m |
| 3 | 0.965452 / 0,965452 | 0.1527 / 0,1527 dB | 1.0177 / 1,0177 | 11.8595 / 11,8595 m | 3.7503 / 3,7503 m |
| 4 | 0.990499 / 0,990499 | 0.0415 / 0,0415 dB | 1.0048 / 1,0048 | 11.7085 / 11,7085 m | 3.7026 / 3,7026 m |

Unquantized reference jitter / Jitter de referência sem quantização: 11.6528 / 11,6528 m at assumed C/N0 25 dB-Hz; 3.6849 / 3,6849 m at assumed 35 dB-Hz.

| Assumed bits / Bits assumidos | Loss at assumed gain factor 0.5 / Perda com fator de ganho assumido de 0,5 | 0.7071 / 0,7071 | 1.0 (design) / 1,0 (projeto) | 1.4142 / 1,4142 | 2.0 / 2,0 |
|---:|---:|---:|---:|---:|---:|
| 1 | 1.9612 / 1,9612 dB | 1.9612 / 1,9612 dB | 1.9612 / 1,9612 dB | 1.9612 / 1,9612 dB | 1.9612 / 1,9612 dB |
| 2 | 1.1872 / 1,1872 dB | 0.6946 / 0,6946 dB | 0.5428 / 0,5428 dB | 0.6445 / 0,6445 dB | 0.8586 / 0,8586 dB |
| 3 | 0.3698 / 0,3698 dB | 0.2107 / 0,2107 dB | 0.1527 / 0,1527 dB | 0.2268 / 0,2268 dB | 0.4351 / 0,4351 dB |
| 4 | 0.1037 / 0,1037 dB | 0.0583 / 0,0583 dB | 0.0415 / 0,0415 dB | 0.0787 / 0,0787 dB | 0.2297 / 0,2297 dB |

Reading: one bit costs about 1.96 dB of C/N0 (efficiency 2/pi) and multiplies coherent jitter by about 1.25, and it is scale-invariant -- no gain control rescues it; two bits cost about 0.54 dB at the design point, three about 0.15 dB and four about 0.04 dB, so the tax belongs to cheap front ends, not to physics. Gain-control error spends the extra bits: two bits with input RMS an assumed factor 0.7071 below design lose about 0.69 dB and an assumed factor 0.5 below about 1.19 dB, more than double the design point, while four bits stay under about 0.23 dB across the whole assumed factor range 0.5-2.0. In metres, at assumed C/N0 25 dB-Hz, spacing 1 chip, loop bandwidth 1 Hz and 1.023 Mchip/s, jitter of about 11.65 m unquantized becomes about 14.60 m with one bit and about 12.40 m with two -- the converter alone can spend more than the spacing-0.1 correlator gains back elsewhere in this file. Consequences for the plan: each layer declares converter bits, gain-control accuracy and measured loss against input level, and no C/N0 budget counts without saying which side of the converter it starts on.

Leitura: um bit custa cerca de 1,96 dB de C/N0 (eficiência 2/π) e multiplica o jitter coerente por cerca de 1,25, e é invariante de escala — nenhum controle de ganho o resgata; dois bits custam cerca de 0,54 dB no ponto de projeto, três cerca de 0,15 dB e quatro cerca de 0,04 dB, logo o imposto é da entrada barata, não da física. Erro de controle de ganho gasta os bits extras: dois bits com RMS de entrada um fator assumido de 0,7071 abaixo do projeto perdem cerca de 0,69 dB e um fator assumido de 0,5 abaixo cerca de 1,19 dB, mais que o dobro do ponto de projeto, enquanto quatro bits ficam abaixo de cerca de 0,23 dB em toda a faixa assumida de fatores 0,5–2,0. Em metros, com C/N0 assumido de 25 dB-Hz, espaçamento de 1 chip, largura do laço de 1 Hz e 1,023 Mchip/s, jitter de cerca de 11,65 m sem quantização vira cerca de 14,60 m com um bit e cerca de 12,40 m com dois — o conversor sozinho pode gastar mais do que o correlator de espaçamento 0,1 ganha de volta em outra parte deste arquivo. Consequências para o plano: cada camada declara bits do conversor, precisão do controle de ganho e perda medida contra nível de entrada, e nenhum orçamento de C/N0 vale sem dizer de que lado do conversor ele começa.

## Receiver noise figure and system temperature / Figura de ruído do receptor e temperatura do sistema

Exact arithmetic under a stated model, not a measurement: noise density N0 = k*(T_ant + T_e), Boltzmann constant k = 1.380649e-23 J/K (exact SI), receiver noise temperature T_e = (F - 1)*T0 with F = 10**(NF/10) and assumed reference T0 = 290 K; the first table assumes a 290 K antenna, so system temperature is 290*F and N0 is about -173.98 + NF dBm/Hz. Range, area and site-count ratios are against the assumed NF 2 dB reference at the stated assumed path-loss exponents. Thermal noise is a floor, not the whole noise -- atmospheric and man-made noise sit on top, decisively at low frequencies -- so every figure is an optimistic bound. Noise figures, antenna temperatures, C/N0 targets, exponents and cable loss are stated sensitivity assumptions, not a claim about any handset or receiver.

Aritmética exata sob modelo declarado, não medição: densidade de ruído N0 = k·(T_ant + T_e), constante de Boltzmann k = 1,380649e-23 J/K (exata do SI), temperatura de ruído do receptor T_e = (F − 1)·T0 com F = 10**(NF/10) e referência assumida T0 = 290 K; a primeira tabela assume antena a 290 K, logo a temperatura do sistema é 290·F e N0 é cerca de −173,98 + NF dBm/Hz. Razões de alcance, área e contagem de sítios são contra a referência assumida de NF de 2 dB nos expoentes assumidos declarados. Ruído térmico é piso, não o ruído inteiro — ruído atmosférico e artificial fica por cima, decisivamente nas frequências baixas —, logo cada número é limite otimista. Figuras de ruído, temperaturas de antena, metas de C/N0, expoentes e perda de cabo são premissas declaradas de sensibilidade, não afirmação sobre aparelho ou receptor algum.

| Assumed noise figure / Figura de ruído assumida | System temperature, 290 K antenna / Temperatura do sistema, antena a 290 K | Noise density N0 / Densidade de ruído N0 | Required power, assumed C/N0 25 dB-Hz / Potência exigida, C/N0 assumido de 25 dB-Hz | Assumed 35 dB-Hz / 35 dB-Hz assumidos | Assumed 45 dB-Hz / 45 dB-Hz assumidos | Jitter multiplier vs NF 2 / Multiplicador de jitter contra NF 2 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 / 1 dB | 365.1 / 365,1 K | -172.975 / -172,975 dBm/Hz | -147.98 / -147,98 dBm | -137.98 / -137,98 dBm | -127.98 / -127,98 dBm | 0.8913 / 0,8913 |
| 2 / 2 dB | 459.6 / 459,6 K | -171.975 / -171,975 dBm/Hz | -146.98 / -146,98 dBm | -136.98 / -136,98 dBm | -126.98 / -126,98 dBm | 1 / 1 |
| 4 / 4 dB | 728.4 / 728,4 K | -169.975 / -169,975 dBm/Hz | -144.98 / -144,98 dBm | -134.98 / -134,98 dBm | -124.98 / -124,98 dBm | 1.2589 / 1,2589 |
| 7 / 7 dB | 1453.4 / 1453,4 K | -166.975 / -166,975 dBm/Hz | -141.98 / -141,98 dBm | -131.98 / -131,98 dBm | -121.98 / -121,98 dBm | 1.7783 / 1,7783 |
| 10 / 10 dB | 2900 / 2900 K | -163.975 / -163,975 dBm/Hz | -138.98 / -138,98 dBm | -128.98 / -128,98 dBm | -118.98 / -118,98 dBm | 2.5119 / 2,5119 |

| Assumed noise figure / Figura de ruído assumida | Range ratio vs NF 2, assumed exponent 2 / Razão de alcance contra NF 2, expoente assumido 2 | Site-count multiplier, exponent 2 / Multiplicador de sítios, expoente 2 | Range ratio, assumed exponent 3.5 / Razão de alcance, expoente assumido 3,5 | Site-count multiplier, exponent 3.5 / Multiplicador de sítios, expoente 3,5 | N0 at assumed 50 K antenna / N0 com antena assumida a 50 K | N0 at assumed 290 K antenna / N0 com antena assumida a 290 K |
|---:|---:|---:|---:|---:|---:|---:|
| 1 / 1 dB | 1.122 / 1,122 | 0.7943 / 0,7943 | 1.068 / 1,068 | 0.8767 / 0,8767 | -177.627 / -177,627 dBm/Hz | -172.975 / -172,975 dBm/Hz |
| 2 / 2 dB | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | -175.183 / -175,183 dBm/Hz | -171.975 / -171,975 dBm/Hz |
| 4 / 4 dB | 0.7943 / 0,7943 | 1.5849 / 1,5849 | 0.8767 / 0,8767 | 1.301 / 1,301 | -171.711 / -171,711 dBm/Hz | -169.975 / -169,975 dBm/Hz |
| 7 / 7 dB | 0.5623 / 0,5623 | 3.1623 / 3,1623 | 0.7197 / 0,7197 | 1.9307 / 1,9307 | -167.759 / -167,759 dBm/Hz | -166.975 / -166,975 dBm/Hz |
| 10 / 10 dB | 0.3981 / 0,3981 | 6.3096 / 6,3096 | 0.5908 / 0,5908 | 2.8651 / 2,8651 | -164.35 / -164,35 dBm/Hz | -163.975 / -163,975 dBm/Hz |

Reading: with an assumed 290 K antenna, noise density runs from about -172.98 dBm/Hz at an assumed noise figure of 1 dB to about -163.98 dBm/Hz at an assumed 10 dB, and required received power follows decibel for decibel -- an assumed C/N0 target of 35 dB-Hz needs about -136.98 dBm at assumed NF 2 dB and about -128.98 dBm at assumed NF 10 dB. That assumed 8 dB gap cuts free-space range to about 0.398 of the NF 2 reference, area to about 0.158 and multiplies the site count for the same covered area by about 6.31 (assumed exponent 3.5: range about 0.591, sites about 2.87), while code jitter at fixed received power grows by about 2.51x -- so the cheapest receiver in the fleet, not the best, sets the density the network must build. Antenna temperature only matters once the receiver is quiet: cooling the antenna from an assumed 290 K to an assumed 50 K gains about 3.21 dB at assumed NF 2 dB but only about 0.38 dB at assumed NF 10 dB, where receiver noise swamps the antenna, and passive cable loss before the first amplifier adds decibel for decibel to noise figure, so an assumed 3 dB of cable before the first gain stage cuts free-space range to about 0.708 before any signal processing. Thermal noise is a floor: atmospheric and man-made noise sit on top of it, decisively at low frequencies, so these are optimistic bounds, not sensitivity promises. Consequences for the plan: each layer declares noise figure (or system temperature), where the first gain stage sits relative to cable and antenna losses, and measured C/N0 against received power per device class.

Leitura: com antena assumida a 290 K, a densidade de ruído vai de cerca de −172,98 dBm/Hz com figura de ruído assumida de 1 dB a cerca de −163,98 dBm/Hz com 10 dB assumidos, e a potência recebida exigida acompanha decibel a decibel — meta assumida de C/N0 de 35 dB-Hz pede cerca de −136,98 dBm com NF assumida de 2 dB e cerca de −128,98 dBm com NF assumida de 10 dB. Essa diferença assumida de 8 dB corta o alcance em espaço livre para cerca de 0,398 da referência de NF 2, a área para cerca de 0,158 e multiplica os sítios para a mesma área coberta por cerca de 6,31 (expoente assumido de 3,5: alcance cerca de 0,591, sítios cerca de 2,87), enquanto o jitter de código a potência recebida fixa cresce cerca de 2,51 vezes — logo é o receptor mais barato da frota, não o melhor, que fixa a densidade que a rede precisa construir. Temperatura de antena só importa com receptor silencioso: resfriar a antena de 290 K para 50 K assumidos ganha cerca de 3,21 dB com NF assumida de 2 dB, mas só cerca de 0,38 dB com NF assumida de 10 dB, onde o ruído do receptor afoga a antena, e perda passiva de cabo antes do primeiro amplificador soma decibel a decibel à figura de ruído, logo 3 dB assumidos de cabo antes do primeiro estágio de ganho cortam o alcance em espaço livre para cerca de 0,708 antes de qualquer processamento. Ruído térmico é piso: ruído atmosférico e artificial fica por cima, decisivamente nas frequências baixas, logo estes são limites otimistas, não promessas de sensibilidade. Consequências para o plano: cada camada declara figura de ruído (ou temperatura do sistema), onde fica o primeiro estágio de ganho em relação a perdas de cabo e antena, e C/N0 medido contra potência recebida por classe de aparelho.

## Oscillator frequency against temperature / Frequência do oscilador contra temperatura

Exact arithmetic under a stated model, not a measurement. Three assumed oscillator classes zeroed at an assumed 25 C reference: uncompensated crystal with assumed parabolic offset -0.04 ppm/C^2, compensated with assumed residual slope 0.02 ppm/C, ovenized with assumed residual slope 0.0001 ppm/C. One ppm is 1 us of time error per second free-running; holdover columns spend assumed budgets of 100 ns and 1 us; carrier offset uses an assumed 900 MHz carrier. Coefficients, temperatures, carrier and budgets are stated sensitivity assumptions, not a claim about any oscillator, handset or cabinet.

Aritmética exata sob modelo declarado, não medição. Três classes assumidas de oscilador zeradas numa referência assumida de 25 °C: cristal sem compensação com desvio parabólico assumido de −0,04 ppm/°C², compensado com inclinação residual assumida de 0,02 ppm/°C, em forno com inclinação residual assumida de 0,0001 ppm/°C. Um ppm é 1 µs de erro de tempo por segundo em corrida livre; as colunas de holdover gastam orçamentos assumidos de 100 ns e 1 µs; o desvio de portadora usa portadora assumida de 900 MHz. Coeficientes, temperaturas, portadora e orçamentos são premissas declaradas de sensibilidade, não afirmação sobre oscilador, aparelho ou caixa algum.

| Assumed enclosure temperature / Temperatura de caixa assumida | Uncompensated offset / Desvio sem compensação | Compensated / Compensado | Ovenized / Em forno | Uncompensated drift / Deriva sem compensação | Compensated drift / Deriva compensado | Ovenized drift / Deriva em forno |
|---:|---:|---:|---:|---:|---:|---:|
| 0 / 0 C / °C | -25 / -25 ppm | -0.5 / -0,5 ppm | -0.0025 / -0,0025 ppm | 90000 / 90000 us/h / µs/h | 1800 / 1800 us/h / µs/h | 9 / 9 us/h / µs/h |
| 25 / 25 C / °C | -0 / -0 ppm | 0 / 0 ppm | 0 / 0 ppm | 0 / 0 us/h / µs/h | 0 / 0 us/h / µs/h | 0 / 0 us/h / µs/h |
| 40 / 40 C / °C | -9 / -9 ppm | 0.3 / 0,3 ppm | 0.0015 / 0,0015 ppm | 32400 / 32400 us/h / µs/h | 1080 / 1080 us/h / µs/h | 5.4 / 5,4 us/h / µs/h |
| 60 / 60 C / °C | -49 / -49 ppm | 0.7 / 0,7 ppm | 0.0035 / 0,0035 ppm | 176400 / 176400 us/h / µs/h | 2520 / 2520 us/h / µs/h | 12.6 / 12,6 us/h / µs/h |
| 85 / 85 C / °C | -144 / -144 ppm | 1.2 / 1,2 ppm | 0.006 / 0,006 ppm | 518400 / 518400 us/h / µs/h | 4320 / 4320 us/h / µs/h | 21.6 / 21,6 us/h / µs/h |

| Assumed enclosure temperature / Temperatura de caixa assumida | Holdover to assumed 100 ns, uncompensated / Holdover até 100 ns assumidos, sem compensação | Compensated / Compensado | Ovenized / Em forno | Carrier offset at assumed 900 MHz, uncompensated / Desvio de portadora a 900 MHz assumidos, sem compensação | Compensated / Compensado | Ovenized / Em forno |
|---:|---:|---:|---:|---:|---:|---:|
| 0 / 0 C / °C | 0.004 / 0,004 s | 0.2 / 0,2 s | 40 / 40 s | 22500 / 22500 Hz | 450 / 450 Hz | 2.25 / 2,25 Hz |
| 25 / 25 C / °C | unbounded in model / ilimitado no modelo | unbounded in model / ilimitado no modelo | unbounded in model / ilimitado no modelo | 0 / 0 Hz | 0 / 0 Hz | 0 / 0 Hz |
| 40 / 40 C / °C | 0.011111 / 0,011111 s | 0.333333 / 0,333333 s | 66.6667 / 66,6667 s | 8100 / 8100 Hz | 270 / 270 Hz | 1.35 / 1,35 Hz |
| 60 / 60 C / °C | 0.002041 / 0,002041 s | 0.142857 / 0,142857 s | 28.5714 / 28,5714 s | 44100 / 44100 Hz | 630 / 630 Hz | 3.15 / 3,15 Hz |
| 85 / 85 C / °C | 0.000694 / 0,000694 s | 0.083333 / 0,083333 s | 16.6667 / 16,6667 s | 129600 / 129600 Hz | 1080 / 1080 Hz | 5.4 / 5,4 Hz |

Assumed warming ramp / Rampa de aquecimento assumida: 25 C to 40 C over 3600 s / de 25 °C a 40 °C em 3600 s -- accumulated time error / erro de tempo acumulado: uncompensated / sem compensação 10800 / 10800 us / µs ; compensated / compensado 540 / 540 us / µs ; ovenized / em forno 2.7 / 2,7 us / µs.

Reading: temperature turns oscillator class into effective drift. At an assumed 60 C enclosure the uncompensated class sits at an assumed -49 ppm -- 49 us of time error per second free-running, about 176.4 ms per hour -- and spends an assumed 100 ns holdover budget in about 2 ms and an assumed 1 us budget in about 20 ms; the compensated class at an assumed 0.7 ppm spends them in about 0.14 s and 1.4 s, and only the ovenized class at an assumed 3.5 ppb holds 100 ns for about 29 s (1 us for about 286 s). At an assumed 85 C the uncompensated offset reaches an assumed -144 ppm and the 100 ns budget lasts under a millisecond. The parabola is one-signed, so cold drifts the same way as hot: at an assumed 0 C the uncompensated class is at an assumed -25 ppm, and a hot day plus cold night do not cancel. The same offset is frequency uncertainty before any Doppler: at an assumed 900 MHz carrier, assumed 49 ppm is about 44.1 kHz of acquisition search width, against about 630 Hz compensated and about 3.2 Hz ovenized, so a hot cheap clock recreates the whole cold-start search by itself. Warming integrates rather than averaging away: an assumed linear ramp from 25 C to 40 C over an hour accumulates about 10.8 ms uncompensated, about 540 us compensated and about 2.7 us ovenized. Consequences for the plan: each layer declares oscillator class and measured offset against temperature over the enclosure range it will actually sit in, holdover quoted at the hottest assumed enclosure temperature rather than at room temperature, and the frequency-search width that offset forces, because a clock specified at 25 C is unspecified where Brazil will run it.

Leitura: a temperatura transforma a classe do oscilador em deriva efetiva. Com caixa a 60 °C assumidos, a classe sem compensação fica em −49 ppm assumidos — 49 µs de erro de tempo por segundo em corrida livre, cerca de 176,4 ms por hora — e gasta orçamento assumido de holdover de 100 ns em cerca de 2 ms e o de 1 µs em cerca de 20 ms; a classe compensada, a 0,7 ppm assumidos, gasta os mesmos em cerca de 0,14 s e 1,4 s, e só a classe em forno, a 3,5 ppb assumidos, segura 100 ns por cerca de 29 s (1 µs por cerca de 286 s). A 85 °C assumidos o desvio sem compensação chega a −144 ppm assumidos e o orçamento de 100 ns dura menos de um milissegundo. A parábola tem sinal único, logo frio deriva para o mesmo lado que calor: a 0 °C assumidos a classe sem compensação está em −25 ppm assumidos, e dia quente mais noite fria não se cancelam. O mesmo desvio é incerteza de frequência antes de qualquer Doppler: em portadora assumida de 900 MHz, 49 ppm assumidos são cerca de 44,1 kHz de largura de busca de aquisição, contra cerca de 630 Hz compensado e cerca de 3,2 Hz em forno, logo relógio barato quente recria sozinho a busca inteira da partida a frio. Aquecimento integra em vez de se anular na média: rampa linear assumida de 25 °C a 40 °C em uma hora acumula cerca de 10,8 ms sem compensação, cerca de 540 µs compensado e cerca de 2,7 µs em forno. Consequências para o plano: cada camada declara classe do oscilador e desvio medido contra temperatura em toda a faixa de caixa em que realmente vai ficar, holdover cotado na temperatura de caixa mais quente assumida e não na ambiente, e a largura de busca de frequência que esse desvio impõe, porque relógio especificado a 25 °C está inespecificado onde o Brasil vai rodá-lo.

## Vegetation attenuation / Atenuação por vegetação

Exact arithmetic under a stated model, not a measurement. Each assumed band carries an assumed specific attenuation in dB per metre of foliage depth, loss capped at an assumed 30 dB saturation ceiling, rain-soaked foliage multiplying the coefficient by an assumed wet factor of 1.5.

Aritmética exata sob modelo declarado, não medição. Cada faixa assumida carrega atenuação específica assumida em dB por metro de profundidade de folhagem, perda limitada a teto de saturação assumido de 30 dB, folhagem encharcada multiplicando o coeficiente por fator úmido assumido de 1,5.

| Assumed frequency / Frequência assumida | Assumed specific attenuation / Atenuação específica assumida | Dry loss at assumed 10/50/100/400 m / Perda seca a 10/50/100/400 m assumidos | Wet loss at assumed 100 m / Perda úmida a 100 m assumidos | Range ratio at assumed 100 m dry / Razão de alcance a 100 m seco assumidos | Site multiplier / Multiplicador de sítios | Jitter multiplier / Multiplicador de jitter | Depth spending assumed 10 dB dry/wet / Profundidade que gasta 10 dB assumidos seco/úmido |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.1 / 0,1 MHz | 0.0005 / 0,0005 dB/m | 0.005 / 0,005/0.025 / 0,025/0.05 / 0,05/0.2 / 0,2 dB | 0.075 / 0,075 dB | 0.9943 / 0,9943 | 1.0116 / 1,0116 | 1.0058 / 1,0058 | 20000 / 20000 / 13333.3 / 13333,3 m |
| 900 / 900 MHz | 0.15 / 0,15 dB/m | 1.5 / 1,5/7.5 / 7,5/15 / 15/30 / 30 dB | 22.5 / 22,5 dB | 0.1778 / 0,1778 | 31.6228 / 31,6228 | 5.6234 / 5,6234 | 66.6667 / 66,6667 / 44.4444 / 44,4444 m |
| 1800 / 1800 MHz | 0.25 / 0,25 dB/m | 2.5 / 2,5/12.5 / 12,5/25 / 25/30 / 30 dB | 30 / 30 dB | 0.0562 / 0,0562 | 316.228 / 316,228 | 17.7828 / 17,7828 | 40 / 40 / 26.6667 / 26,6667 m |
| 3500 / 3500 MHz | 0.4 / 0,4 dB/m | 4 / 4/20 / 20/30 / 30/30 / 30 dB | 30 / 30 dB | 0.0316 / 0,0316 | 1000 / 1000 | 31.6228 / 31,6228 | 25 / 25 / 16.6667 / 16,6667 m |

| Assumed elevation through assumed 30 m canopy / Elevação assumida através de dossel assumido de 30 m | Slant path / Caminho inclinado | Dry loss at assumed 0.1/900/1800/3500 MHz / Perda seca a 0,1/900/1.800/3.500 MHz assumidos |
|---:|---:|---:|
| 90 / 90 degrees / graus | 30 / 30 m | 0.015 / 0,015/4.5 / 4,5/7.5 / 7,5/12 / 12 dB |
| 30 / 30 degrees / graus | 60 / 60 m | 0.03 / 0,03/9 / 9/15 / 15/24 / 24 dB |
| 10 / 10 degrees / graus | 172.763 / 172,763 m | 0.0864 / 0,0864/25.9145 / 25,9145/30 / 30/30 / 30 dB |

Reading: the canopy is a frequency filter. At an assumed 0.1 MHz even an assumed 400 m of foliage costs only about 0.2 dB dry, while at an assumed 900 MHz an assumed 100 m costs about 15 dB dry and about 22.5 dB wet -- range cut to about 0.178, about 31.6 times the sites, jitter about 5.62 times -- and a low link through an assumed 30 m canopy pays about 25.9 dB where the overhead link pays about 4.5 dB. Coefficients are stated assumptions, not measurements; forest strata need measured foliage loss by season, elevated antennas, the low-frequency layer, or no coverage claim.

Leitura: o dossel é um filtro de frequência. A 0,1 MHz assumidos mesmo 400 m assumidos de folhagem custam só cerca de 0,2 dB seco, enquanto a 900 MHz assumidos 100 m assumidos custam cerca de 15 dB seco e cerca de 22,5 dB úmido — alcance cortado para cerca de 0,178, cerca de 31,6 vezes os sítios, jitter cerca de 5,62 vezes — e enlace baixo através de dossel assumido de 30 m paga cerca de 25,9 dB onde o enlace vertical paga cerca de 4,5 dB. Coeficientes são premissas declaradas, não medições; estratos de floresta pedem perda de folhagem medida por estação, antenas elevadas, a camada de baixa frequência, ou nenhuma alegação de cobertura.

## Smoothing lag / Atraso de suavização

Exact discrete arithmetic for a first-order exponential smoother (gain alpha, assumed sample interval 1 s, assumed independent input sigma 15 m), not a measurement. Output sigma is sigma_in*sqrt(alpha/(2-alpha)); under constant velocity the estimate trails the truth by lag_time = dt*(1-alpha)/alpha.

Aritmética discreta exata para suavizador exponencial de primeira ordem (ganho alfa, intervalo de amostra assumido de 1 s, sigma de entrada independente assumido de 15 m), não medição. O sigma de saída é sigma_entrada*sqrt(alfa/(2-alfa)); em velocidade constante a estimativa fica atrás da verdade por atraso = dt*(1-alfa)/alfa.

| Assumed gain / Ganho assumido | Output sigma / Sigma de saída | Lag time / Tempo de atraso | Lag at assumed 1.4 m/s / Atraso a 1,4 m/s assumidos | Total RMS walking / RMS total andando | Lag at assumed 50 km/h / Atraso a 50 km/h assumidos | Total RMS at 50 km/h / RMS total a 50 km/h | Turn mismatch / Descasa-mento em curva | Step residual after 3 samples / Resíduo do degrau após 3 amostras | Samples to shed 95% of step / Amostras para perder 95% do degrau |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 / 0,5 | 8.6603 / 8,6603 m | 1 / 1 s | 1.4 / 1,4 m | 8.7727 / 8,7727 m | 13.8889 / 13,8889 m | 16.3677 / 16,3677 m | 1.929 / 1,929 m | 12.5 / 12,5 m | 4.3219 / 4,3219 |
| 0.25 / 0,25 | 5.6695 / 5,6695 m | 3 / 3 s | 4.2 / 4,2 m | 7.0557 / 7,0557 m | 41.6667 / 41,6667 m | 42.0506 / 42,0506 m | 17.3611 / 17,3611 m | 42.1875 / 42,1875 m | 10.4133 / 10,4133 |
| 0.1 / 0,1 | 3.4412 / 3,4412 m | 9 / 9 s | 12.6 / 12,6 m | 13.0615 / 13,0615 m | 125 / 125 m | 125.0474 / 125,0474 m | 156.25 / 156,25 m | 72.9 / 72,9 m | 28.4332 / 28,4332 |

Turn mismatch assumes an assumed 50 km/h turn on an assumed 50 m radius (about 3.86 m/s^2) and the simplified bound 0.5*a*lag_time^2; step residual assumes an assumed 100 m step. / O descasamento em curva assume curva a 50 km/h assumidos em raio assumido de 50 m (cerca de 3,86 m/s²) e o limitante simplificado 0,5*a*atraso²; o resíduo do degrau assume degrau assumido de 100 m.

Reading: smoothing buys noise reduction with lag, and the exchange rate depends on speed. At an assumed walking 1.4 m/s, gain 0.25 is the best of the three (total RMS about 7.06 m, against 8.77 m at gain 0.5 and 13.06 m at gain 0.1); at an assumed 50 km/h the same gain trails about 41.7 m behind, for a total of about 42.1 m -- worse than the raw 15 m fixes it was smoothing -- while gain 0.5 trails about 13.9 m for a total of about 16.4 m. A velocity state removes the steady ramp lag, but unmodelled acceleration still displaces truth from the model (about 17.4 m at 3 s of effective lag in the assumed turn, simplified bound), and reacquisition is slow: after an assumed 100 m step, gain 0.25 still carries about 42.2 m of it after 3 samples and needs about 10.4 samples to shed 95%. Gains, speeds, turn and step are stated assumptions. Consequences for the plan: each layer declares filter type and gain or process noise per speed class, the lag in metres at that speed, and step and turn response measured in the pilot, because a smoothed sigma quoted without its lag is a position the user occupied seconds ago.

Leitura: suavizar compra redução de ruído com atraso, e a taxa de câmbio depende da velocidade. Andando a 1,4 m/s assumidos, ganho 0,25 é o melhor dos três (RMS total de cerca de 7,06 m, contra 8,77 m com ganho 0,5 e 13,06 m com ganho 0,1); a 50 km/h assumidos o mesmo ganho fica cerca de 41,7 m atrás, total de cerca de 42,1 m — pior que os fixes crus de 15 m que ele suavizava — enquanto ganho 0,5 fica cerca de 13,9 m atrás, total de cerca de 16,4 m. Estado de velocidade remove o atraso estacionário em rampa, mas aceleração não modelada ainda desloca a verdade do modelo (cerca de 17,4 m com 3 s de atraso efetivo na curva assumida, limitante simplificado), e a reaquisição é lenta: após degrau assumido de 100 m, ganho 0,25 ainda carrega cerca de 42,2 m dele após 3 amostras e precisa de cerca de 10,4 amostras para perder 95%. Ganhos, velocidades, curva e degrau são premissas declaradas. Consequências para o plano: cada camada declara tipo de filtro e ganho ou ruído de processo por classe de velocidade, o atraso em metros naquela velocidade, e resposta a degrau e curva medida no piloto, porque sigma suavizado cotado sem o atraso é uma posição que o usuário ocupou segundos atrás.

## Robust contamination: mean vs median / Contaminação robusta: média × mediana

Exact mixture arithmetic, not a measurement: assumed 1-D fix error (1-eps)*N(0, 10 m) + eps*N(0, 100 m), assumed n 25. Mean variance is mixture variance/n; median variance is the asymptotic 1/(4*n*f(0)^2).

Aritmética exata de mistura, não medição: erro 1D de fix assumido (1-eps)*N(0, 10 m) + eps*N(0, 100 m), n assumido de 25. A variância da média é a variância da mistura/n; a da mediana é a assintótica 1/(4*n*f(0)^2).

| Assumed contaminated fraction / Fração contaminada assumida | Mean sigma / Sigma da média | Median sigma / Sigma da mediana | Mean/median ratio / Razão média/mediana |
|---:|---:|---:|---:|
| 0 / 0 | 2.0 / 2,0 m | 2.5066 / 2,5066 m | 0.7979 / 0,7979 |
| 0.01 / 0,01 | 2.8213 / 2,8213 m | 2.5294 / 2,5294 m | 1.1154 / 1,1154 |
| 0.05 / 0,05 | 4.8785 / 4,8785 m | 2.6247 / 2,6247 m | 1.8587 / 1,8587 |
| 0.10 / 0,10 | 6.603 / 6,603 m | 2.7545 / 2,7545 m | 2.3971 / 2,3971 |
| 0.20 / 0,20 | 9.1214 / 9,1214 m | 3.0569 / 3,0569 m | 2.9839 / 2,9839 |

Reading: clean, the median loses by about 1.253, but the crossover is at a contaminated fraction of only about 0.0059 -- under 1% bad fixes already make the plain mean the worse aggregator. At 10% contamination an assumed 2 m target needs about 273 fixes by mean against about 48 by median, and one assumed 300 m outlier biases the mean by 60 m at n 5 and 12 m at n 25 (breakdown 1/n, against about 50% for the median). Consequences for the plan: robust aggregation (median, trimmed mean or Huber) with contaminated fraction estimated per stratum, sample targets declaring estimator and assumed contamination, and no plain mean by default; a majority one-sided bias is not removed by a median and needs its own treatment.

Leitura: limpa, a mediana perde por cerca de 1,253, mas o cruzamento ocorre a fração contaminada de só cerca de 0,0059 — menos de 1% de fixes ruins já torna a média simples o pior agregador. A 10% de contaminação, meta assumida de 2 m pede cerca de 273 fixes pela média contra cerca de 48 pela mediana, e um outlier assumido de 300 m enviesa a média em 60 m a n 5 e 12 m a n 25 (ruptura 1/n, contra cerca de 50% da mediana). Consequências para o plano: agregação robusta (mediana, média aparada ou Huber) com fração contaminada estimada por estrato, metas de amostra declarando estimador e contaminação assumida, e nenhuma média simples por padrão; viés majoritário de um só lado não é removido por mediana e exige tratamento próprio.

## Magnetic declination / Declinação magnética

Exact geometry, not a measurement: a constant heading error theta displaces a dead-reckoned track cross-track by d*sin(theta) and shortens it along-track by d*(1-cos(theta)). Declination, residual, secular rate, spatial gradient, inclination and tilt below are all stated assumptions; no value states the real declination anywhere.

Geometria exata, não medição: erro constante de rumo teta desloca a trajetória estimada transversalmente por d*sin(teta) e a encurta longitudinalmente por d*(1-cos(teta)). Declinação, resíduo, variação secular, gradiente espacial, inclinação e tilt abaixo são todos premissas declaradas; nenhum valor afirma a declinação real de lugar algum.

| Assumed declination / Declinação assumida | Cross-track in 100 m / Transversal em 100 m | Cross-track in 1,000 m / Transversal em 1.000 m | Along-track shortfall in 1,000 m / Falta longitudinal em 1.000 m | Distance to assumed 30 m budget / Distância até orçamento assumido de 30 m | Distance to assumed 10 m budget / Distância até orçamento assumido de 10 m |
|---:|---:|---:|---:|---:|---:|
| 1 / 1 degrees / graus | 1.7452 / 1,7452 m | 17.4524 / 17,4524 m | 0.1523 / 0,1523 m | 1718.9607 / 1.718,9607 m | 572.9869 / 572,9869 m |
| 5 / 5 degrees / graus | 8.7156 / 8,7156 m | 87.1557 / 87,1557 m | 3.8053 / 3,8053 m | 344.2114 / 344,2114 m | 114.7371 / 114,7371 m |
| 10 / 10 degrees / graus | 17.3648 / 17,3648 m | 173.6482 / 173,6482 m | 15.1922 / 15,1922 m | 172.7631 / 172,7631 m | 57.5877 / 57,5877 m |
| 20 / 20 degrees / graus | 34.202 / 34,202 m | 342.0201 / 342,0201 m | 60.3074 / 60,3074 m | 87.7141 / 87,7141 m | 29.238 / 29,238 m |

| Assumed residual after correction / Resíduo assumido após correção | Cross-track in 1,000 m / Transversal em 1.000 m | Distance to assumed 30 m budget / Distância até orçamento assumido de 30 m |
|---:|---:|---:|
| 0.5 / 0,5 degrees / graus | 8.7265 / 8,7265 m | 3437.7904 / 3.437,7904 m |
| 1 / 1 degrees / graus | 17.4524 / 17,4524 m | 1718.9607 / 1.718,9607 m |
| 2 / 2 degrees / graus | 34.8995 / 34,8995 m | 859.6113 / 859,6113 m |

Assumed secular variation 0.1 degrees/year rebuilds a 0.5-degree residual in 5 years and 1 degree in 10 years; assumed 0.2 degrees/year rebuilds 1 degree in 5 years and 2 degrees in 10 years. Assumed spatial gradient 1 degree per 200 km: using a grid value 50 km away leaves an assumed 0.25-degree residual (about 4.3633 m in 1,000 m), 100 km away 0.5 degrees (about 8.7265 m). Simplified tilt model atan(tan(inclination)*sin(tilt)) with assumed inclination 35 degrees: assumed tilt 2/5/10 degrees gives heading error about 1.3999/3.4923/6.9326 degrees, cross-track in 1,000 m about 24.4296/60.9138/120.7008 m, and distance to the assumed 30 m budget about 1228.0186/492.4994/248.5485 m.

Variação secular assumida de 0,1 grau/ano reconstrói resíduo de 0,5 grau em 5 anos e 1 grau em 10 anos; 0,2 grau/ano assumidos reconstrói 1 grau em 5 anos e 2 graus em 10 anos. Gradiente espacial assumido de 1 grau por 200 km: usar valor de grade a 50 km de distância deixa resíduo assumido de 0,25 grau (cerca de 4,3633 m em 1.000 m), a 100 km, 0,5 grau (cerca de 8,7265 m). Modelo simplificado de tilt atan(tan(inclinação)*sin(tilt)) com inclinação assumida de 35 graus: tilt assumido de 2/5/10 graus dá erro de rumo de cerca de 1,3999/3,4923/6,9326 graus, transversal em 1.000 m de cerca de 24,4296/60,9138/120,7008 m e distância até o orçamento assumido de 30 m de cerca de 1.228,0186/492,4994/248,5485 m.

Reading: uncorrected declination is not noise to average away -- it is a heading bias that walks the whole track sideways, consuming an assumed 30 m cross-track budget after only about 87.7 m at an assumed 20 degrees and about 172.8 m at an assumed 10 degrees. Correction moves the problem to model currency and tilt: an assumed 0.5-degree residual still costs about 8.73 m per kilometre, an unupdated model rebuilds degree-scale residuals within years at assumed secular rates, and assumed handset tilt dominates the residual once declination is corrected. Consequences for the plan: every compass layer declares the correction applied (model, epoch, validity, offline grid embarked before the crisis), residual heading error after correction, tilt compensation, local magnetic-interference calibration, and the correction interval that residual imposes; raw magnetic heading is never displayed as true heading.

Leitura: declinação sem correção não é ruído para tirar média — é viés de rumo que desloca a trajetória inteira para o lado, consumindo orçamento transversal assumido de 30 m após só cerca de 87,7 m a 20 graus assumidos e cerca de 172,8 m a 10 graus assumidos. A correção move o problema para vigência do modelo e tilt: resíduo assumido de 0,5 grau ainda custa cerca de 8,73 m por quilômetro, modelo sem atualização reconstrói resíduos de ordem de grau em poucos anos às taxas seculares assumidas, e tilt assumido do aparelho domina o resíduo depois de corrigida a declinação. Consequências para o plano: cada camada de bússola declara correção aplicada (modelo, época, validade, grade offline embarcada antes da crise), resíduo de rumo após correção, compensação de tilt, calibração de interferência magnética local e o intervalo de correção que esse resíduo impõe; rumo magnético cru nunca é exibido como rumo verdadeiro.

## Barometer altitude / Altura barométrica

Exact hydrostatic arithmetic, not a measurement: assumed air density 1.2 kg/m3 and g = 9.80665 m/s2 give about 11.768 Pa per metre and about 8.4976 m per hPa; an assumed 3 m floor is about 35.3039 Pa. Reference error, drift, column-temperature error, indoor offset, horizontal gradient and sensor noise below are all stated assumptions; no value states any real sensor, building or weather regime.

Aritmética hidrostática exata, não medição: densidade do ar assumida de 1,2 kg/m³ e g = 9,80665 m/s² dão cerca de 11,768 Pa por metro e cerca de 8,4976 m por hPa; um andar assumido de 3 m são cerca de 35,3039 Pa. Erro de referência, deriva, erro de temperatura da coluna, deslocamento interno, gradiente horizontal e ruído de sensor abaixo são todos premissas declaradas; nenhum valor afirma sensor, prédio ou regime meteorológico reais.

| Assumed reference-pressure error / Erro assumido de pressão de referência | Altitude error / Erro de altura |
|---:|---:|
| 0.1 / 0,1 hPa | 0.8498 / 0,8498 m |
| 1 / 1 hPa | 8.4976 / 8,4976 m |
| 3 / 3 hPa | 25.4929 / 25,4929 m |
| 10 / 10 hPa | 84.9764 / 84,9764 m |
| 30 / 30 hPa | 254.9291 / 254,9291 m |

| Assumed drift / Deriva assumida | Hours to assumed 3 m budget / Horas até orçamento assumido de 3 m | Hours to assumed 10 m budget / Horas até orçamento assumido de 10 m |
|---:|---:|---:|
| 0.1 / 0,1 hPa/h | 3.5304 / 3,5304 h | 11.768 / 11,768 h |
| 0.5 / 0,5 hPa/h | 0.7061 / 0,7061 h | 2.3536 / 2,3536 h |
| 1 / 1 hPa/h | 0.353 / 0,353 h | 1.1768 / 1,1768 h |
| 2 / 2 hPa/h | 0.1765 / 0,1765 h | 0.5884 / 0,5884 h |

Assumed 10 K mean column-temperature error (assumed reference 288.15 K) scales a height difference by about 3.4704%: about 1.0411 m in an assumed 30 m, 3.4704 m in 100 m and 34.7041 m in 1,000 m. Assumed indoor pressurization offsets of 10/25/50 Pa displace altitude by about 0.8498/2.1244/4.2488 m. Assumed horizontal gradient of 1 hPa per 100 km leaves about 0.8498 m using a reference 10 km away, 4.2488 m at 50 km and 8.4976 m at 100 km; at an assumed 3 hPa per 100 km, about 2.5493/12.7465/25.4929 m. Assumed sensor noise of 5 Pa RMS is about 0.4249 m per sample and about 0.0425 m averaged over an assumed 100 independent samples.

Erro assumido de 10 K na temperatura média da coluna (referência assumida de 288,15 K) escala um desnível em cerca de 3,4704%: cerca de 1,0411 m em 30 m assumidos, 3,4704 m em 100 m e 34,7041 m em 1.000 m. Deslocamentos assumidos de pressurização interna de 10/25/50 Pa deslocam a altura em cerca de 0,8498/2,1244/4,2488 m. Gradiente horizontal assumido de 1 hPa por 100 km deixa cerca de 0,8498 m usando referência a 10 km, 4,2488 m a 50 km e 8,4976 m a 100 km; a 3 hPa por 100 km assumidos, cerca de 2,5493/12,7465/25,4929 m. Ruído de sensor assumido de 5 Pa RMS é cerca de 0,4249 m por amostra e cerca de 0,0425 m com média de 100 amostras independentes assumidas.

Reading: absolute barometric height without recent recalibration is dominated by weather, not by the sensor -- an assumed 10 hPa stale reference is about 84.98 m, while assumed sensor noise is under half a metre per sample. Calibration is a perishable: an assumed one-floor budget lasts tens of minutes at assumed drift rates of 0.5-1 hPa/h, indoor pressurization alone can exceed one floor, and a distant reference imports its own gradient residual. Consequences for the plan: barometric height is published only with calibration point and time, declared maximum age per error budget (floor vs relief), reference-pressure source, distance and age, assumed column temperature, indoor-pressurization treatment, and uncertainty growing with time since calibration; floor identification requires recalibration on entry or an indoor reference, and unrecalibrated absolute height is a wide band, never a point number.

Leitura: altura barométrica absoluta sem recalibração recente é dominada pelo tempo meteorológico, não pelo sensor — referência desatualizada em 10 hPa assumidos são cerca de 84,98 m, enquanto o ruído de sensor assumido fica abaixo de meio metro por amostra. Calibração é perecível: orçamento assumido de um andar dura dezenas de minutos a derivas assumidas de 0,5–1 hPa/h, a pressurização interna sozinha pode passar de um andar e referência distante importa o resíduo do seu gradiente. Consequências para o plano: altura barométrica só é publicada com ponto e instante da calibração, idade máxima declarada por orçamento de erro (andar × relevo), fonte, distância e idade da pressão de referência, temperatura assumida da coluna, tratamento de pressurização interna e incerteza que cresce com o tempo desde a calibração; identificação de andar exige recalibração na entrada ou referência interna, e altura absoluta sem recalibração é faixa larga, nunca número pontual.

## Angle of arrival (AoA) bearing / Ângulo de chegada (AoA)

Exact geometry under assumed premises, not a measurement: cross-track error is d*sin(theta) for bearing error theta at distance d; the array model sigma_theta ~ 1/(2*pi*(D/lambda)*sqrt(2*SNR)) is an assumed order-of-magnitude model. Bearing errors, distances, budget, intersection angles, frequencies, SNR and calibration bias below are all stated assumptions; no value states any real array, handset or deployment.

Geometria exata sob premissas assumidas, não medição: o erro transversal é d·sen(θ) para erro de marcação θ a distância d; o modelo de arranjo σθ ≈ 1/(2π·(D/λ)·√(2·SNR)) é modelo assumido de ordem de grandeza. Erros de marcação, distâncias, orçamento, ângulos de interseção, frequências, SNR e viés de calibração abaixo são todos premissas declaradas; nenhum valor afirma arranjo, aparelho ou implantação reais.

| Assumed bearing error / Erro de marcação assumido | Cross-track at assumed 100 m / Transversal a 100 m assumidos | At 500 m / A 500 m | At 1,000 m / A 1.000 m | Max distance for assumed 30 m budget / Distância máxima p/ orçamento assumido de 30 m |
|---:|---:|---:|---:|---:|
| 1 / 1 deg | 1.7452 / 1,7452 m | 8.7262 / 8,7262 m | 17.4524 / 17,4524 m | 1718.9607 / 1.718,9607 m |
| 3 / 3 deg | 5.2336 / 5,2336 m | 26.168 / 26,168 m | 52.336 / 52,336 m | 573.2197 / 573,2197 m |
| 5 / 5 deg | 8.7156 / 8,7156 m | 43.5779 / 43,5779 m | 87.1557 / 87,1557 m | 344.2114 / 344,2114 m |
| 10 / 10 deg | 17.3648 / 17,3648 m | 86.8241 / 86,8241 m | 173.6482 / 173,6482 m | 172.7631 / 172,7631 m |

| Assumed distance / Distância assumida | Max bearing error for assumed 30 m budget / Erro de marcação máximo p/ orçamento assumido de 30 m |
|---:|---:|
| 100 / 100 m | 17.4576 / 17,4576 deg |
| 300 / 300 m | 5.7392 / 5,7392 deg |
| 500 / 500 m | 3.4398 / 3,4398 deg |
| 1000 / 1.000 m | 1.7191 / 1,7191 deg |
| 3000 / 3.000 m | 0.573 / 0,573 deg |

Two bearings intersect with a 1/sin(phi) error multiplier: assumed phi of 90/60/30/15/10 degrees gives about 1.0/1.1547/2.0/3.8637/5.7588. Reaching the assumed 1.7191-degree budget angle at 1,000 m needs, under the assumed array model, an aperture of about 1.1861 wavelengths: about 0.3951 m at an assumed 900 MHz and assumed 10 dB SNR, about 0.1249 m at an assumed 20 dB SNR, and about 0.1482 m at an assumed 2.4 GHz and assumed 10 dB SNR. An assumed 2-degree calibration/orientation bias is about 3.4899 m systematic at an assumed 100 m, 17.4497 m at 500 m and 34.8995 m at 1,000 m, and does not average away.

Duas marcações intersectam com multiplicador de erro 1/sen(φ): φ assumido de 90/60/30/15/10 graus dá cerca de 1,0/1,1547/2,0/3,8637/5,7588. Atingir o ângulo de orçamento assumido de 1,7191 grau a 1.000 m pede, no modelo de arranjo assumido, abertura de cerca de 1,1861 comprimentos de onda: cerca de 0,3951 m a 900 MHz e SNR assumido de 10 dB, cerca de 0,1249 m a SNR assumido de 20 dB e cerca de 0,1482 m a 2,4 GHz e SNR assumido de 10 dB. Viés assumido de calibração/orientação de 2 graus são cerca de 3,4899 m sistemáticos a 100 m assumidos, 17,4497 m a 500 m e 34,8995 m a 1.000 m, e não média com amostras.

Reading: angular precision without distance is not a specification -- the same assumed 5-degree bearing is single-digit metres at 100 m and most of a city block at 1,000 m, and an assumed 30 m budget caps a 5-degree bearing layer at about 344 m range. The aperture arithmetic adds a physical floor: at assumed sub-GHz frequencies and modest SNR the array that earns a kilometre-class bearing is larger than a handset, so AoA belongs to short-range anchors or infrastructure arrays unless frequency and SNR say otherwise in the stratum. Consequences for the plan: AoA is published only with maximum distance per error budget (maximum theta), minimum intersection angle between bearings, array aperture, SNR and frequency, and calibration bias measured per device class; angular precision is never quoted without the distance at which it holds.

Leitura: precisão angular sem distância não é especificação — a mesma marcação assumida de 5 graus é dígito único de metros a 100 m e quase um quarteirão a 1.000 m, e orçamento assumido de 30 m limita uma camada de marcação de 5 graus a cerca de 344 m de alcance. A aritmética de abertura adiciona um piso físico: a frequências sub-GHz assumidas e SNR modesto, o arranjo que ganha marcação de classe quilométrica é maior que um celular, logo AoA pertence a âncoras de curto alcance ou arranjos de infraestrutura, salvo se frequência e SNR disserem o contrário no estrato. Consequências para o plano: AoA só é publicado com distância máxima por orçamento de erro (θ máximo), ângulo mínimo de interseção entre marcações, abertura, SNR e frequência do arranjo e viés de calibração medido por classe de aparelho; precisão angular nunca é cotada sem a distância a que ela vale.

## RSSI ranging / Distância por força de sinal (RSSI)

Exact arithmetic under the assumed log-distance model P = P0 - 10*n*log10(d/d0) + X, with X Gaussian of assumed sigma in dB and assumed exponent n, not a measurement. Exponents, sigmas, distances, calibration offset and factor budget below are all stated assumptions; no value states any real handset, operator or environment.

Aritmética exata sob o modelo log-distância assumido P = P0 − 10·n·log10(d/d0) + X, com X gaussiano de sigma assumido em dB e expoente n assumido, não medição. Expoentes, sigmas, distâncias, diferença de calibração e orçamento de fator abaixo são todos premissas declaradas; nenhum valor afirma aparelho, operadora ou ambiente reais.

| Assumed exponent n / Expoente n assumido | Assumed sigma / Sigma assumido | 1-sigma factor / Fator de 1 sigma | 1-sigma interval at assumed 100 m / Intervalo de 1 sigma a 100 m assumidos | At assumed 1,000 m / A 1.000 m assumidos | Rate of errors above 2x / Taxa de erro acima de 2× | Mean-bias factor / Fator de viés da média |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 3 dB | 1.4125 / 1,4125 | 70.7946-141.2538 / 70,7946–141,2538 m | 707.9458-1412.5375 / 707,9458–1.412,5375 m | 0.0448 / 0,0448 | 1.0615 / 1,0615 |
| 2 | 6 dB | 1.9953 / 1,9953 | 50.1187-199.5262 / 50,1187–199,5262 m | 501.1872-1995.2623 / 501,1872–1.995,2623 m | 0.3157 / 0,3157 | 1.2695 / 1,2695 |
| 2 | 10 dB | 3.1623 / 3,1623 | 31.6228-316.2278 / 31,6228–316,2278 m | 316.2278-3162.2777 / 316,2278–3.162,2777 m | 0.5471 / 0,5471 | 1.9401 / 1,9401 |
| 3 | 6 dB | 1.5849 / 1,5849 | 63.0957-158.4893 / 63,0957–158,4893 m | 630.9573-1584.8932 / 630,9573–1.584,8932 m | 0.1323 / 0,1323 | 1.1119 / 1,1119 |
| 4 | 6 dB | 1.4125 / 1,4125 | 70.7946-141.2538 / 70,7946–141,2538 m | 707.9458-1412.5375 / 707,9458–1.412,5375 m | 0.0448 / 0,0448 | 1.0615 / 1,0615 |

An assumed 3 dB reference (P0) difference between device classes is a systematic factor of about 1.4125 at assumed n = 2, about 1.2589 at n = 3 and about 1.1885 at n = 4, the same in every measurement from that device. A wrong exponent grows with distance: assumed true n = 3 read as 2 estimates about 3.1623x the true distance at assumed d/d0 = 10 and 10.0x at d/d0 = 100; assumed true n = 2 read as 3 estimates about 0.4642x at d/d0 = 10 and about 0.2154x at d/d0 = 100. Taking assumed sigma from 6 dB to 1 dB needs about 36 independent samples, for a 1-sigma factor of about 1.1220 at assumed n = 2; for an assumed 1-sigma factor of at most 1.3, effective sigma must be at most about 2.2789 dB at n = 2, about 3.4183 dB at n = 3 and about 4.5577 dB at n = 4.

Diferença assumida de 3 dB de referência (P0) entre classes de aparelho é fator sistemático de cerca de 1,4125 a n = 2 assumido, cerca de 1,2589 a n = 3 e cerca de 1,1885 a n = 4, igual em todas as medições daquele aparelho. Expoente errado cresce com a distância: n verdadeiro assumido de 3 lido como 2 estima cerca de 3,1623× a distância real a d/d0 = 10 assumido e 10,0× a d/d0 = 100; n verdadeiro assumido de 2 lido como 3 estima cerca de 0,4642× a d/d0 = 10 e cerca de 0,2154× a d/d0 = 100. Reduzir sigma assumido de 6 dB a 1 dB pede cerca de 36 amostras independentes, para fator de 1 sigma de cerca de 1,1220 a n = 2 assumido; para fator de 1 sigma assumido de no máximo 1,3, sigma efetivo precisa ser de no máximo cerca de 2,2789 dB a n = 2, cerca de 3,4183 dB a n = 3 e cerca de 4,5577 dB a n = 4.

Reading: RSSI error is a factor, not a metre band -- at assumed n = 2 and sigma 6 dB the same 1-sigma factor of about 2 is roughly 50-200 m at 100 m and 500-2,000 m at 1,000 m, about 31.6% of estimates err by more than 2x, and the metre mean is biased about 1.27x upward even with symmetric noise. Calibration and exponent errors are systematic and distance-growing, so no single national table and no amount of time averaging at one spot repairs them. Consequences for the plan: RSSI enters only as a weak, relative constraint in fusion with time-of-flight layers, never as a pseudorange with a fixed sigma in metres; every estimate declares n and reference per environment stratum and device class with its calibration method, measured sigma and effective sigma after averaging with declared correlation, 1-sigma factor and rate of errors above 2x per stratum, lognormal-bias correction or filtering in the log domain, and the maximum distance at which the promised metre band holds.

Leitura: erro de RSSI é fator, não faixa em metros — a n = 2 e sigma de 6 dB assumidos, o mesmo fator de 1 sigma de cerca de 2 é aproximadamente 50–200 m a 100 m e 500–2.000 m a 1.000 m, cerca de 31,6% das estimativas erram por mais de 2×, e a média em metros é enviesada cerca de 1,27× para cima mesmo com ruído simétrico. Erros de calibração e de expoente são sistemáticos e crescem com a distância, logo nenhuma tabela nacional única e nenhuma média temporal parado os repara. Consequências para o plano: RSSI entra só como restrição fraca e relativa na fusão com camadas de tempo de voo, nunca como pseudodistância com sigma fixo em metros; toda estimativa declara n e referência por estrato de ambiente e classe de aparelho com método de calibração, sigma medido e sigma efetivo após média com correlação declarada, fator de 1 sigma e taxa de erro maior que 2× por estrato, correção do viés lognormal ou filtro no domínio logarítmico, e distância máxima em que a faixa em metros prometida vale.

## Map matching (snap-to-road) / Casamento com o mapa (snap-to-road)

Exact arithmetic under a declared model -- Gaussian cross-track error of assumed sigma, parallel roads an assumed separation D apart, snap to the nearest road, wrong-road rate Q(D/(2*sigma)) -- not a measurement. Separations, sigmas, budgets and crossing angles below are all stated assumptions; no value states any real street grid or handset.

Aritmética exata sob modelo declarado — erro transversal gaussiano de sigma assumido, vias paralelas separadas de D assumido, snap para a via mais próxima, taxa de via errada Q(D/(2·sigma)) — não medição. Separações, sigmas, orçamentos e ângulos de cruzamento abaixo são todos premissas declaradas; nenhum valor afirma malha viária ou aparelho reais.

| Assumed separation D / Separação D assumida | Assumed cross-track sigma / Sigma transversal assumido | Wrong-road rate / Taxa de via errada | Wrong-snap jump RMS / RMS do salto de snap errado |
|---:|---:|---:|---:|
| 20 / 20 m | 5 / 5 m | 0.0228 / 0,0228 | 3.0166 / 3,0166 m |
| 20 / 20 m | 10 / 10 m | 0.1587 / 0,1587 | 7.9663 / 7,9663 m |
| 20 / 20 m | 15 / 15 m | 0.2525 / 0,2525 | 10.0497 / 10,0497 m |
| 20 / 20 m | 30 / 30 m | 0.3694 / 0,3694 | 12.1563 / 12,1563 m |
| 30 / 30 m | 5 / 5 m | 0.0013 / 0,0013 | 1.1022 / 1,1022 m |
| 30 / 30 m | 10 / 10 m | 0.0668 / 0,0668 | 7.7541 / 7,7541 m |
| 30 / 30 m | 15 / 15 m | 0.1587 / 0,1587 | 11.9495 / 11,9495 m |
| 30 / 30 m | 30 / 30 m | 0.3085 / 0,3085 | 16.6638 / 16,6638 m |
| 50 / 50 m | 5 / 5 m | 0.0 / 0,0 | 0.0268 / 0,0268 m |
| 50 / 50 m | 10 / 10 m | 0.0062 / 0,0062 | 3.9401 / 3,9401 m |
| 50 / 50 m | 15 / 15 m | 0.0478 / 0,0478 | 10.9305 / 10,9305 m |
| 50 / 50 m | 30 / 30 m | 0.2023 / 0,2023 | 22.4905 / 22,4905 m |

Inverting: an assumed wrong-road rate of at most 1% needs cross-track sigma of at most about 4.2986 m at assumed D = 20 m, about 6.4479 m at D = 30 m and about 10.7465 m at D = 50 m; for at most 0.1%, about 3.236 m, 4.854 m and 8.09 m respectively. Roads crossing at an assumed 5/10/30 degrees separate laterally by an assumed 30 m only after about 344.2114/172.7631/60.0 m travelled; parallel roads share a heading and never separate by heading.

Invertendo: taxa assumida de via errada de no máximo 1% exige sigma transversal de no máximo cerca de 4,2986 m a D = 20 m assumidos, cerca de 6,4479 m a D = 30 m e cerca de 10,7465 m a D = 50 m; para no máximo 0,1%, cerca de 3,236 m, 4,854 m e 8,09 m, respectivamente. Vias que se cruzam a 5/10/30 graus assumidos só se separam lateralmente de 30 m assumidos após cerca de 344,2114/172,7631/60,0 m percorridos; vias paralelas têm o mesmo rumo e nunca se separam por rumo.

Reading: the snap hides error until it jumps -- a correct snap displays zero cross-track error however large the raw error was, a wrong snap displaces the displayed position by the full separation, and at assumed D = 30 m with assumed sigma = 10 m the wrong-road rate of about 6.68% already contributes about 7.75 m RMS of jump, more than the precision the screen suggests. Snap reliability is set by grid spacing against cross-track sigma: the plan's 30 m urban target read as a sigma would snap to the wrong parallel road in about 30.85% of independent fixes at assumed 30 m separation, so a dense-grid stratum needs single-digit-metre cross-track sigma, trajectory history or an independent layer before the snap is trustworthy, and heading resolves crossings only after hundreds of metres at shallow angles, never parallels. Consequences for the plan: every snapped position declares raw position and uncertainty before the snap, chosen road with probability or margin over the second candidate, minimum grid separation in the stratum, wrong-road rate measured in the pilot per grid stratum (dense/parallel/isolated), off-road behaviour and embedded-map centreline error; public metrics are never collected only over snapped positions, and the pilot reports raw and snapped side by side.

Leitura: o snap esconde o erro até saltar — snap certo exibe erro transversal zero por maior que fosse o erro bruto, snap errado desloca a posição exibida da separação inteira e, a D = 30 m e sigma = 10 m assumidos, a taxa de via errada de cerca de 6,68% já contribui cerca de 7,75 m RMS de salto, mais que a precisão que a tela sugere. A confiabilidade do snap é fixada pelo espaçamento da malha contra o sigma transversal: a meta urbana de 30 m do plano, lida como sigma, erraria a via paralela em cerca de 30,85% das posições independentes a separação assumida de 30 m, logo estrato de malha densa exige sigma transversal de um dígito de metros, histórico de trajetória ou camada independente antes de o snap ser confiável, e rumo resolve cruzamentos só após centenas de metros em ângulos rasos, nunca paralelas. Consequências para o plano: toda posição com snap declara posição bruta e incerteza antes do snap, via escolhida com probabilidade ou margem para a segunda candidata, separação mínima da malha no estrato, taxa de via errada medida no piloto por estrato de malha (densa/paralela/isolada), comportamento fora de via e erro de eixo do mapa embarcado; métricas públicas nunca são coletadas só sobre posições com snap, e o piloto reporta bruto e com snap lado a lado.

## Step counting / Contagem de passos

Exact arithmetic under stated premises, not a measurement: assumed stride 0.75 m, assumed scale errors, budgets, step-to-step coefficient of variation, calibration targets, false-step rates and heading errors. No value states any real handset or person.

Aritmética exata sob premissas declaradas, não medição: passo assumido de 0,75 m, erros de escala, orçamentos, coeficiente de variação passo a passo, metas de calibração, taxas de passos falsos e erros de rumo assumidos. Nenhum valor afirma aparelho ou pessoa reais.

| Assumed scale error / Erro de escala assumido | Distance to assumed 30 m budget / Distância até orçamento assumido de 30 m | Distance to assumed 5 m allocation / Distância até alocação assumida de 5 m |
|---:|---:|---:|
| 1% | 3000 / 3.000 m | 500 / 500 m |
| 2% | 1500 / 1.500 m | 250 / 250 m |
| 5% | 600 / 600 m | 100 / 100 m |
| 10% | 300 / 300 m | 50 / 50 m |

Random step-to-step variation at assumed 5% coefficient of variation gives sigma of about 1.1859 m over an assumed 1,000 steps (750 m) and 3.75 m over 10,000 steps (7,500 m), while an assumed 5% systematic error over 750 m is 37.5 m, over 30 times larger. Calibration at assumed 5% CV needs about 100 steps (75 m of known course) for an assumed 0.5% standard error and about 625 steps (468.75 m) for 0.2%; an assumed 10% context shift after calibration returns the 30 m budget to about 300 m. False steps while stationary at assumed 1/2 per minute drift about 45/90 m/h along the current heading. Assumed 2% scale combined with assumed heading error of 1/3 degrees in root-sum-square consumes 30 m after about 1130.1721/535.24 m.

Variação aleatória passo a passo a coeficiente de variação assumido de 5% gera sigma de cerca de 1,1859 m em 1.000 passos assumidos (750 m) e 3,75 m em 10.000 passos (7.500 m), enquanto erro sistemático assumido de 5% em 750 m vale 37,5 m, mais de 30 vezes o aleatório. Calibração a CV assumido de 5% pede cerca de 100 passos (75 m de trecho conhecido) para erro-padrão assumido de 0,5% e cerca de 625 passos (468,75 m) para 0,2%; deslocamento assumido de contexto de 10% após calibrar devolve o orçamento de 30 m a cerca de 300 m. Passos falsos parado a 1/2 por minuto assumidos derivam cerca de 45/90 m/h na direção do rumo vigente. Escala assumida de 2% combinada com erro de rumo assumido de 1/3 graus em soma quadrática consome 30 m após cerca de 1.130,1721/535,24 m.

Reading: step counting between fixes is governed by systematic stride scale, not by step-to-step randomness -- the random sigma stays in single metres over kilometres while a few percent of scale error spends the whole urban budget in hundreds of metres, and missed steps, context shifts and stationary false steps all enter through the same scale or drift terms. Consequences for the plan: the step bridge declares calibrated stride and calibration context per device class, missed/extra-step rate measured in the pilot, stillness detection with residual false-step rate, maximum bridge distance per budget from the systematic term, and calibration invalidation on context change; displayed uncertainty grows linearly with distance since the last fix, never as square-root-of-N sigma alone.

Leitura: a contagem de passos entre correções é governada pela escala sistemática do passo, não pela aleatoriedade passo a passo — o sigma aleatório fica em metros de um dígito por quilômetros enquanto poucos por cento de erro de escala gastam todo o orçamento urbano em centenas de metros, e passos perdidos, mudanças de contexto e passos falsos parado entram todos pelos mesmos termos de escala ou deriva. Consequências para o plano: a ponte por passos declara comprimento de passo calibrado e contexto da calibração por classe de aparelho, taxa de passos perdidos/extras medida no piloto, detecção de imobilidade com taxa falsa residual, distância máxima de ponte por orçamento a partir do termo sistemático e invalidação da calibração ao mudar de contexto; a incerteza exibida cresce linearmente com a distância desde a última correção, nunca como sigma de raiz de N sozinho.

## Inertial bias / Viés inercial

Exact arithmetic under stated premises, not a measurement: assumed gravity 9.80665 m/s2, assumed accelerometer biases, residual tilts, gyro biases, speeds and budgets. Step counting, map matching and zero-velocity updates are mitigations, not part of this pure-inertial model. No value states any real sensor or handset.

Aritmética exata sob premissas declaradas, não medição: gravidade assumida de 9,80665 m/s², vieses de acelerômetro, tilts residuais, vieses de giroscópio, velocidades e orçamentos assumidos. Contagem de passos, casamento com o mapa e atualizações de velocidade zero são mitigações, não parte deste modelo inercial puro. Nenhum valor afirma sensor ou aparelho reais.

| Assumed accel bias / Viés de acelerômetro assumido | Error at assumed 60 s / Erro em 60 s assumidos | Time to assumed 30 m / Tempo até 30 m assumidos | Time to assumed 5 m / Tempo até 5 m assumidos |
|---:|---:|---:|---:|
| 0.1 / 0,1 mg | 1.7652 / 1,7652 m | 247.3519 / 247,3519 s | 100.981 / 100,981 s |
| 1 / 1 mg | 17.652 / 17,652 m | 78.2195 / 78,2195 s | 31.933 / 31,933 s |
| 10 / 10 mg | 176.5197 / 176,5197 m | 24.7352 / 24,7352 s | 10.0981 / 10,0981 s |

Gravity leakage dominates: assumed residual tilt of 0.05/0.1/0.5/1 degrees projects about 0.8727/1.7453/8.7265/17.4524 mg equivalent, about 15.4042/30.8085/154.0405/308.0694 m over an assumed 60 s, exhausting an assumed 30 m budget in about 83.732/59.2075/26.4786/18.7235 s. An assumed gyro bias of 1/10/100 degrees/h errs heading by about 0.1667/1.6667/16.6667 degrees in 10 min, but cross-track error grows with t squared: 30 m cross-track in about 2973.2003/940.2085/297.32 s walking at an assumed 1.4 m/s and about 642.2847/203.1083/64.2285 s at an assumed 30 m/s. Doubling bridge time quadruples every one of these errors.

O vazamento de gravidade domina: tilt residual assumido de 0,05/0,1/0,5/1 grau projeta cerca de 0,8727/1,7453/8,7265/17,4524 mg equivalentes, cerca de 15,4042/30,8085/154,0405/308,0694 m em 60 s assumidos, esgotando orçamento assumido de 30 m em cerca de 83,732/59,2075/26,4786/18,7235 s. Viés de giroscópio assumido de 1/10/100 graus/h erra o rumo em cerca de 0,1667/1,6667/16,6667 graus em 10 min, mas o erro transversal cresce com t²: 30 m transversais em cerca de 2.973,2003/940,2085/297,32 s a pé, a 1,4 m/s assumidos, e cerca de 642,2847/203,1083/64,2285 s a 30 m/s assumidos. Dobrar o tempo de ponte quadruplica cada um desses erros.

Reading: the inertial bridge is governed by time squared, not distance -- a constant bias or a tenth of a degree of residual tilt spends the whole urban budget in about a minute even without moving, while the linear heading/scale model of the plan only spends it by travelling. Consequences for the plan: the sensor bridge declares assumed or measured accelerometer and gyro biases, residual tilt, maximum bridge time per budget from the t-squared term, and active mitigations (zero-velocity updates, steps, map, corrected compass) per device and speed class; displayed uncertainty grows with t squared since the last fix, time and distance since the fix are published together, and beyond the declared bridge time the position is declared degraded, never a frozen point.

Leitura: a ponte inercial é governada pelo tempo ao quadrado, não pela distância — um viés constante ou um décimo de grau de tilt residual gasta todo o orçamento urbano em cerca de um minuto mesmo sem se mover, enquanto o modelo linear de rumo/escala do plano só o gasta ao percorrer distância. Consequências para o plano: a ponte por sensores declara vieses de acelerômetro e giroscópio assumidos ou medidos, tilt residual, tempo máximo de ponte por orçamento a partir do termo t² e mitigações ativas (velocidade zero, passos, mapa, bússola corrigida) por classe de aparelho e de velocidade; a incerteza exibida cresce com t² desde a última correção, tempo e distância desde a correção são publicados juntos e, além do tempo de ponte declarado, a posição é declarada degradada, nunca ponto congelado.

## Atmospheric noise above kT / Ruído atmosférico acima de k·T

Exact arithmetic under stated premises, not a measurement: k exact in the SI, assumed T0 of 290 K (k*T0 about -173.98 dBm/Hz), assumed external noise Fa above k*T0, assumed C/N0 target of 35 dB-Hz, assumed bandwidth of 20 kHz and assumed path-loss exponent of 3.5. The model is stationary Gaussian noise plus ideal blanking; real impulsive noise can degrade discriminators beyond it. No value states any real band, site, season or Brazilian measurement.

Aritmética exata sob premissas declaradas, não medição: k exata no SI, T0 assumido de 290 K (k·T0 cerca de −173,98 dBm/Hz), ruído externo assumido Fa acima de k·T0, meta assumida de C/N0 de 35 dB-Hz, largura assumida de 20 kHz e expoente de perda assumido de 3,5. O modelo é ruído gaussiano estacionário mais blanking ideal; ruído impulsivo real pode degradar discriminadores além dele. Nenhum valor afirma faixa, sítio, estação ou medição brasileira reais.

| Assumed Fa / Fa assumido | Noise density / Densidade de ruído | Required power / Potência exigida | Power factor / Fator de potência | Free-space range / Alcance espaço livre | Exponent-3.5 range / Alcance expoente 3,5 | Exponent-3.5 sites / Sítios expoente 3,5 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 dB | -173.98 / −173,98 dBm/Hz | -138.98 / −138,98 dBm | 1x | 1x | 1x | 1x |
| 20 dB | -153.98 / −153,98 dBm/Hz | -118.98 / −118,98 dBm | 100x | 0.1x | 0.2683x | x13.89 / ×13,89 |
| 40 dB | -133.98 / −133,98 dBm/Hz | -98.98 / −98,98 dBm | 10,000x / 10.000× | 0.01x | 0.0720x / 0,0720× | x193 / ×193 |
| 60 dB | -113.98 / −113,98 dBm/Hz | -78.98 / −78,98 dBm | 1,000,000x / 1.000.000× | 0.001x | 0.0193x / 0,0193× | x2,683 / ×2.683 |

Total noise in the assumed 20 kHz is about -130.96/-110.96/-90.96/-70.96 dBm at assumed Fa of 0/20/40/60 dB. An assumed Fa swing of 10 dB across season, hour or place multiplies required power and free-space site count by 10x (assumed 20 dB: 100x, range 0.1x), so coverage designed at the noise median is not coverage at the bad percentile. Blanking an assumed 1%/10%/50% of samples costs about 0.044/0.458/3.010 dB of integration, compensable with about x1.010/x1.111/x2 time.

O ruído total nos 20 kHz assumidos é cerca de −130,96/−110,96/−90,96/−70,96 dBm a Fa assumido de 0/20/40/60 dB. Variação assumida de Fa de 10 dB entre estação, hora ou local multiplica potência exigida e sítios em espaço livre por 10× (20 dB assumidos: 100×, alcance 0,1×), logo cobertura desenhada na mediana do ruído não é cobertura no percentil ruim. Apagar 1%/10%/50% assumidos das amostras custa cerca de 0,044/0,458/3,010 dB de integração, compensável com tempo cerca de ×1,010/×1,111/×2.

Reading: sensitivity quoted against the thermal floor is an optimistic bound that can err by orders of magnitude on the long-wave layer -- assumed Fa moves required power, range and site count together, and its seasonal/hourly swing moves them again. Consequences for the plan: each layer declares measured Fa at a percentile (not only the median) per site, season and hour, the blanking fraction at the bad percentile, and power/range/sites quoted against that percentile, never against k*T alone; the pilot measures Fa along Brazilian routes and seasons before fixing transmitter power or station count.

Leitura: sensibilidade cotada contra o piso térmico é limite otimista que pode errar por ordens de grandeza na camada de onda longa — Fa assumido move potência exigida, alcance e contagem de sítios juntos, e sua variação sazonal/horária move tudo de novo. Consequências para o plano: cada camada declara Fa medido em percentil (não só mediana) por sítio, estação do ano e hora, fração de blanking no percentil ruim e potência/alcance/sítios cotados contra esse percentil, nunca contra k·T sozinho; o piloto mede Fa ao longo de trajetos e estações brasileiros antes de fixar potência de transmissor ou contagem de estações.

## eLoran short-antenna efficiency / Eficiência da antena curta eLoran

Exact arithmetic under stated premises, not a measurement or an antenna design: assumed 100 kHz (wavelength about 2,997.92 m, quarter wavelength about 749.48 m), short monopole over assumed perfect ground, Rr = 40*pi^2*(h/lambda)^2 ohm without top loading and exactly 4x with ideal top loading, efficiency Rr/(Rr + assumed loss resistance), assumed 100 kW radiated only for scale, and assumed ground radius equal to mast height for footprint scale. Perfect ground and ideal top loading are optimistic ceilings; real losses (finite ground, tuning coil, insulators, corona) are compressed into the assumed loss. No value states any real site, transmitter or network.

Aritmética exata sob premissas declaradas, não medição nem projeto de antena: 100 kHz assumidos (comprimento de onda cerca de 2.997,92 m, quarto de onda cerca de 749,48 m), monopolo curto sobre solo perfeito assumido, Rr = 40π²(h/λ)² Ω sem carga de topo e exatamente 4× com carga de topo ideal, eficiência Rr/(Rr + resistência de perda assumida), 100 kW irradiados assumidos só para escala e raio de terra assumido igual à altura do mastro para escala de pegada. Solo perfeito e carga de topo ideal são tetos otimistas; perdas reais (solo finito, bobina de sintonia, isoladores, corona) estão comprimidas na perda assumida. Nenhum valor afirma sítio, transmissor ou rede reais.

| Assumed mast / Mastro assumido | Top loading / Carga de topo | Rr | Base current / Corrente de base | Efficiency at 1/2/5 ohm loss / Eficiência a perda de 1/2/5 Ω | Input for 100 kW radiated at 2 ohm / Entrada p/ 100 kW irradiados a 2 Ω | Ground area / Área de terra |
|---:|---|---:|---:|---|---:|---:|
| 100 m | none / nenhuma | 0.439 / 0,439 Ω | 477.1 / 477,1 A rms | 30.5% / 30,5% · 18.0% / 18,0% · 8.1% / 8,1% | 555 kW | 3.14 / 3,14 ha |
| 100 m | ideal | 1.757 / 1,757 Ω | 238.6 / 238,6 A rms | 63.7% / 63,7% · 46.8% / 46,8% · 26.0% / 26,0% | 214 kW | 3.14 / 3,14 ha |
| 200 m | none / nenhuma | 1.757 / 1,757 Ω | 238.6 / 238,6 A rms | 63.7% / 63,7% · 46.8% / 46,8% · 26.0% / 26,0% | 214 kW | 12.57 / 12,57 ha |
| 200 m | ideal | 7.028 / 7,028 Ω | 119.3 / 119,3 A rms | 87.5% / 87,5% · 77.8% / 77,8% · 58.4% / 58,4% | 128 kW | 12.57 / 12,57 ha |
| 300 m | none / nenhuma | 3.953 / 3,953 Ω | 159.0 / 159,0 A rms | 79.8% / 79,8% · 66.4% / 66,4% · 44.2% / 44,2% | 151 kW | 28.27 / 28,27 ha |
| 300 m | ideal | 15.813 / 15,813 Ω | 79.5 / 79,5 A rms | 94.1% / 94,1% · 88.8% / 88,8% · 76.0% / 76,0% | 113 kW | 28.27 / 28,27 ha |

Between the extreme assumed cases -- 100 m without top loading at an assumed 5 ohm loss (about 8.1%, about 1,238 kW input) and 300 m with ideal top loading at an assumed 1 ohm loss (about 94.1%, about 106 kW input) -- input power for the same assumed radiated power differs by more than 10x. The mobile layer pays no such tax: at assumed 900/3,500 MHz a quarter wavelength is about 8.33/2.14 cm and a resonant monopole with the classic textbook Rr of about 36.5 ohm is about 94.8% efficient at the same assumed 2 ohm loss.

Entre os casos assumidos extremos — 100 m sem carga de topo a perda assumida de 5 Ω (cerca de 8,1%, cerca de 1.238 kW de entrada) e 300 m com carga de topo ideal a perda assumida de 1 Ω (cerca de 94,1%, cerca de 106 kW de entrada) — a potência de entrada para a mesma potência irradiada assumida difere por mais de 10×. A camada móvel não paga esse imposto: a 900/3.500 MHz assumidos um quarto de onda é cerca de 8,33/2,14 cm e monopolo ressonante com Rr clássico de livro de cerca de 36,5 Ω tem eficiência de cerca de 94,8% com a mesma perda assumida de 2 Ω.

Reading: height, top loading and ground-system loss resistance are first-order site cost variables, and "an X kW transmitter" is ambiguous by a factor of several until input and radiated power are separated; backup power follows input power and land acquisition follows the ground system. Consequences for the plan: every eLoran site budget declares height, top-loading type, loss resistance measured/estimated over Brazilian soil, resulting efficiency, and input and radiated power separately.

Leitura: altura, carga de topo e resistência de perda do sistema de terra são variáveis de custo de primeira ordem do sítio, e "transmissor de X kW" é ambíguo por fator de vários até separar potência de entrada e irradiada; energia de reserva segue a entrada e aquisição de área segue o sistema de terra. Consequências para o plano: cada orçamento de sítio eLoran declara altura, tipo de carga de topo, resistência de perda medida/estimada sobre solo brasileiro, eficiência resultante e potências de entrada e irradiada separadas.

## Seasonal re-measurement: paired design / Remedida sazonal: desenho pareado

Exact normal-approximation arithmetic under stated premises, not a field result: the same calibration points are measured in two seasons, the paired difference per point has assumed standard deviation sigma_d, and detecting a mean seasonal shift delta at two-sided 5% significance and 80% power needs n = ((1.960 + 0.842) * sigma_d / delta)^2 paired points, rounded up. Assumed 20% attrition inflates points to recruit, not points to analyse. No value states any real Brazilian seasonal shift, noise or site; sigma_d and the between-season correlation are premises the pilot must measure per stratum.

Aritmética normal exata sob premissas declaradas, não resultado de campo: os mesmos pontos de calibração são medidos em duas estações, a diferença pareada por ponto tem desvio-padrão assumido sigma_d, e detectar deslocamento médio sazonal delta a 5% de significância bilateral e 80% de poder pede n = ((1,960 + 0,842) × sigma_d / delta)² pontos pareados, arredondado para cima. Perda assumida de 20% infla os pontos a recrutar, não os a analisar. Nenhum valor afirma deslocamento sazonal, ruído ou sítio brasileiro real; sigma_d e a correlação entre estações são premissas que o piloto deve medir por estrato.

| Assumed paired SD / DP pareado assumido | Points for 5 ns (about 1.50 m) / Pontos p/ 5 ns (cerca de 1,50 m) | Points for 10 ns (about 3.00 m) / Pontos p/ 10 ns (cerca de 3,00 m) | Points for 20 ns (about 6.00 m) / Pontos p/ 20 ns (cerca de 6,00 m) |
|---:|---:|---:|---:|
| 10 ns | 32 | 8 | 2 |
| 20 ns | 126 | 32 (recruit 40 / recrutar 40) | 8 |
| 50 ns | 785 | 197 | 50 |

Pairing pays through correlation rho between seasons at the same point, sigma_d = sigma * sqrt(2 * (1 - rho)): at an assumed per-season sigma of 20 ns and an assumed 10 ns shift, rho of 0 / 0.5 / 0.8 / 0.9 needs 63 / 32 / 13 / 7 paired points, while different points each season need 63 points per season. With only 25 paired points at an assumed sigma_d of 20 ns the smallest detectable mean shift is about 11.21 ns (about 3.36 m); with 100 points, about 5.60 ns (about 1.68 m). Testing an assumed 20 strata at 5% each gives about 64.2% probability of at least one false alarm; a Bonferroni correction multiplies the required sample by about 1.90.

Parear paga pela correlação rho entre estações no mesmo ponto, sigma_d = sigma × √(2 × (1 − rho)): a sigma assumido de 20 ns por estação e deslocamento assumido de 10 ns, rho de 0 / 0,5 / 0,8 / 0,9 pede 63 / 32 / 13 / 7 pontos pareados, enquanto pontos diferentes a cada estação pedem 63 pontos por estação. Com apenas 25 pontos pareados a sigma_d assumido de 20 ns, o menor deslocamento médio detectável é cerca de 11,21 ns (cerca de 3,36 m); com 100 pontos, cerca de 5,60 ns (cerca de 1,68 m). Testar 20 estratos assumidos a 5% cada um dá cerca de 64,2% de probabilidade de pelo menos um alarme falso; correção de Bonferroni multiplica a amostra exigida por cerca de 1,90.

Reading: seasonal stability is a sample-size claim before it is a propagation claim, and a mean near zero does not prove it -- point shifts of opposite sign cancel in the mean while every point is wrong. Consequences for the plan: seasonal re-measurement is pre-registered as a paired design per stratum, publishing paired SD, between-season correlation, RMS and percentiles of paired differences, attrition, the multiple-strata correction, and the smallest shift detectable with the points actually re-measured.

Leitura: estabilidade sazonal é afirmação de tamanho de amostra antes de ser afirmação de propagação, e média perto de zero não a prova — deslocamentos pontuais de sinais opostos cancelam na média enquanto cada ponto está errado. Consequências para o plano: a remedida sazonal é pré-registrada como desenho pareado por estrato, publicando DP pareado, correlação entre estações, RMS e percentis das diferenças pareadas, perda de pontos, correção para múltiplos estratos e o menor deslocamento detectável com os pontos efetivamente remedidos.

## Brazilian pricing uncertainty / Incerteza de precificação brasileira

Exact arithmetic under stated premises on a normalised median site cost of 1, not a Brazilian price: lognormal cost with assumed log-sigma s (mean exp(s^2/2), P80/P90 at exp(z*s) over the median), an assumed 25 sites whose total coefficient of variation is CV_site * sqrt((1 + (N-1)*rho)/N) at assumed common-factor correlation rho (portfolio P80 by normal approximation, 1 + z80*CV), currency multiplier 1 + imported_share * depreciation, tax gross-up 1/(1-t) for an assumed tax fraction t included in the gross price, and escalation (1+m)^n. No value states any real quote, tax rate, exchange rate, escalation or supplier.

Aritmética exata sob premissas declaradas sobre custo mediano de sítio normalizado de 1, não preço brasileiro: custo lognormal com sigma logarítmico assumido s (média exp(s²/2), P80/P90 em exp(z·s) sobre a mediana), 25 sítios assumidos cujo coeficiente de variação total é CV_sítio × √((1 + (N−1)·rho)/N) a correlação de fator comum assumida rho (P80 do portfólio por aproximação normal, 1 + z80·CV), multiplicador cambial 1 + parcela_importada × depreciação, gross-up tributário 1/(1−t) para fração tributária assumida t embutida no preço bruto e reajuste (1+m)^n. Nenhum valor afirma cotação, alíquota, câmbio, reajuste ou fornecedor reais.

| Assumed log-sigma / Sigma log assumido | Mean over median / Média sobre mediana | P80 over median / P80 sobre mediana | P90 over median / P90 sobre mediana | Site CV / CV do sítio |
|---:|---:|---:|---:|---:|
| 0.2 / 0,2 | 1.0202 / 1,0202 | 1.1833 / 1,1833 | 1.2922 / 1,2922 | 20.2% / 20,2% |
| 0.4 / 0,4 | 1.0833 / 1,0833 | 1.4002 / 1,4002 | 1.6697 / 1,6697 | 41.7% / 41,7% |
| 0.6 / 0,6 | 1.1972 / 1,1972 | 1.6569 / 1,6569 | 2.1575 / 2,1575 | 65.8% / 65,8% |

Across the assumed 25 sites at assumed log-sigma 0.4, portfolio CV is about 8.3% / 22.0% / 30.0% / 37.4% / 41.7% at assumed correlation 0 / 0.25 / 0.5 / 0.8 / 1, with portfolio P80 about 1.070 / 1.186 / 1.253 / 1.315 / 1.351 times the mean: common factors (currency, taxes, logistics, single supplier) do not diversify. Currency: assumed imported share 30% / 60% / 90% with assumed depreciation 20% gives total multipliers 1.06 / 1.12 / 1.18, and with assumed depreciation 50% gives 1.15 / 1.30 / 1.45. Tax gross-up: assumed included fraction 10% / 25% / 40% gives gross over net 1.111 / 1.333 / 1.667, not 1.10 / 1.25 / 1.40. Escalation: assumed 0.5% per month for 12 / 24 assumed months gives 1.062 / 1.127; assumed 1% per month gives 1.127 / 1.270.

Entre os 25 sítios assumidos a sigma log assumido de 0,4, o CV do portfólio é cerca de 8,3% / 22,0% / 30,0% / 37,4% / 41,7% a correlação assumida de 0 / 0,25 / 0,5 / 0,8 / 1, com P80 do portfólio cerca de 1,070 / 1,186 / 1,253 / 1,315 / 1,351 vez a média: fatores comuns (câmbio, tributos, logística, fornecedor único) não diversificam. Câmbio: parcela importada assumida de 30% / 60% / 90% com depreciação assumida de 20% dá multiplicadores totais de 1,06 / 1,12 / 1,18, e com depreciação assumida de 50% dá 1,15 / 1,30 / 1,45. Gross-up tributário: fração embutida assumida de 10% / 25% / 40% dá bruto sobre líquido de 1,111 / 1,333 / 1,667, não 1,10 / 1,25 / 1,40. Reajuste: 0,5% ao mês assumidos por 12 / 24 meses assumidos dá 1,062 / 1,127; 1% ao mês assumido dá 1,127 / 1,270.

Reading: a point quote is a median at best, and the contingency that protects the programme lives in the correlated part that site-averaging cannot remove. Consequences for the plan: every priced item declares median, log-sigma and P80, imported share, tax treatment with its gross-up formula, quote validity and escalation index; contingency is held at portfolio level against an explicitly assumed common-factor correlation, and foreign unit costs enter only as one input to the median, never as the budget.

Leitura: cotação pontual é mediana na melhor hipótese, e a contingência que protege o programa mora na parte correlacionada que a média entre sítios não remove. Consequências para o plano: cada item precificado declara mediana, sigma logarítmico e P80, parcela importada, tratamento tributário com sua fórmula de gross-up, validade da cotação e índice de reajuste; a contingência é mantida no nível do portfólio contra correlação de fator comum explicitamente assumida, e custos unitários estrangeiros entram só como um insumo da mediana, nunca como o orçamento.

## Differential correction age / Idade da correção diferencial

Exact Ornstein–Uhlenbeck arithmetic under stated premises, not a measurement of any Brazilian path: the time-varying part of the ground-propagation delay left after the static correction grid has assumed stationary sigma and assumed correlation time tau. Holding the last broadcast correction at full weight carries residual sigma × sqrt(2 × (1 − exp(−age/tau))); the optimal decay predictor, shrinking the correction toward its mean by exp(−age/tau), carries sigma × sqrt(1 − exp(−2×age/tau)) and never exceeds the uncorrected sigma. No value states any real delay, correlation time or update rate; sigma and tau are premises the pilot must measure per path class, biome and season.

Aritmética exata de Ornstein–Uhlenbeck sob premissas declaradas, não medição de trajeto brasileiro algum: a parte variável no tempo do atraso de propagação sobre o solo que resta após a grade estática de correção tem sigma estacionário assumido e tempo de correlação assumido tau. Segurar a última correção difundida em peso cheio carrega resíduo sigma × √(2 × (1 − exp(−idade/tau))); o preditor ótimo de decaimento, encolhendo a correção rumo à média por exp(−idade/tau), carrega sigma × √(1 − exp(−2×idade/tau)) e nunca passa do sigma sem correção. Nenhum valor afirma atraso, tempo de correlação ou cadência reais; sigma e tau são premissas que o piloto deve medir por classe de trajeto, bioma e estação do ano.

| Assumed correlation time, sigma 50 ns / Tempo de correlação assumido, sigma de 50 ns | Hold residual at age 5 / 15 / 60 / 360 min / Resíduo segurando a 5 / 15 / 60 / 360 min de idade | Decay residual at 60 / 360 min / Resíduo com decaimento a 60 / 360 min |
|---:|---:|---:|
| 1 h | 20.0 / 33.3 / 56.2 / 70.6 ns | 46.5 / 50.0 ns |
| 6 h | 8.3 / 14.3 / 27.7 / 56.2 ns | 26.6 / 46.5 ns |
| 24 h | 4.2 / 7.2 / 14.3 / 33.3 ns | 14.1 / 31.4 ns |

Holding passes the uncorrected sigma once age exceeds about 0.693 × tau (ln 2): past that point an old correction at full weight is worse than none, while decay is never worse. Inverting against an assumed 20 ns residual budget, maximum correction age at assumed sigma of 50 ns is about 5.0 / 30.0 / 120.1 minutes (hold) or 5.2 / 31.4 / 125.5 minutes (decay) at assumed tau of 1 / 6 / 24 h; at assumed sigma of 100 ns and tau of 6 h it is only about 7.3 minutes, and at assumed sigma of 25 ns and tau of 6 h about 138.8 minutes.

Segurar passa do sigma sem correção quando a idade excede cerca de 0,693 × tau (ln 2): além desse ponto, correção velha em peso cheio é pior que nenhuma, enquanto decair nunca é pior. Invertendo contra orçamento de resíduo assumido de 20 ns, a idade máxima da correção a sigma assumido de 50 ns é cerca de 5,0 / 30,0 / 120,1 minutos (segurando) ou 5,2 / 31,4 / 125,5 minutos (decaindo) a tau assumido de 1 / 6 / 24 h; a sigma assumido de 100 ns e tau de 6 h é só cerca de 7,3 minutos, e a sigma assumido de 25 ns e tau de 6 h cerca de 138,8 minutos.

Reading: update cadence is not an operations detail but a term in the error budget, set by how fast the variable delay decorrelates on real paths. Consequences for the plan: the differential protocol declares broadcast interval plus latency as a guaranteed maximum correction age, carries epoch and estimated correlation time per path class, biome and season, requires receivers to decay expired corrections toward the mean instead of holding them at full weight, and the pilot measures sigma and tau of the variable part before any cadence or accuracy is promised.

Leitura: cadência de atualização não é detalhe de operação, é termo do orçamento de erro, definido pela rapidez com que o atraso variável decorrelaciona em trajetos reais. Consequências para o plano: o protocolo diferencial declara intervalo de difusão mais latência como idade máxima garantida da correção, carrega época e tempo de correlação estimado por classe de trajeto, bioma e estação do ano, exige que receptores decaiam correções vencidas rumo à média em vez de segurá-las em peso cheio, e o piloto mede sigma e tau da parte variável antes de qualquer cadência ou precisão ser prometida.

## Integrity time-to-alert / Tempo até o alerta de integridade

Exact linear-ramp arithmetic under stated premises, not a claim about any real fault, receiver or service: a fault whose position error grows at an assumed constant rate crosses an assumed detection threshold of 15 m, and only after an assumed end-to-end latency (monitor decision, wait for the next alert broadcast, receiver application) does the user stop trusting the output. The error at alert is threshold + rate x latency, and the latency that still respects an assumed alert limit of 30 m is (30 - 15) / rate. No value states any real fault rate, threshold, limit or latency; the pilot must measure the latency chain end to end with injected faults and declare which ramp rates the alert promise covers.

Aritmética exata de rampa linear sob premissas declaradas, não afirmação sobre falha, receptor ou serviço reais: uma falha cujo erro de posição cresce a taxa constante assumida cruza limiar de detecção assumido de 15 m, e só após latência de ponta a ponta assumida (decisão do monitor, espera pela próxima difusão de alerta, aplicação no receptor) o usuário para de confiar na saída. O erro no alerta é limiar + taxa x latência, e a latência que ainda respeita limite de alerta assumido de 30 m é (30 - 15) / taxa. Nenhum valor afirma taxa de falha, limiar, limite ou latência reais; o piloto deve medir a cadeia de latência de ponta a ponta com falhas injetadas e declarar quais taxas de rampa a promessa de alerta cobre.

| Assumed ramp rate / Taxa de rampa assumida | Seconds to 15 m threshold / Segundos até o limiar de 15 m | Max latency after threshold for 30 m limit / Latência máxima após o limiar p/ limite de 30 m | Error at alert, latency 6 / 30 / 60 / 300 s / Erro no alerta, latência de 6 / 30 / 60 / 300 s |
|---:|---:|---:|---:|
| 0.05 m/s / 0,05 m/s | 300 | 300 s | 15.3 / 16.5 / 18.0 / 30.0 m |
| 0.1 m/s / 0,1 m/s | 150 | 150 s | 15.6 / 18.0 / 21.0 / 45.0 m |
| 0.5 m/s / 0,5 m/s | 30 | 30 s | 18.0 / 30.0 / 45.0 / 165.0 m |
| 1 m/s | 15 | 15 s | 21 / 45 / 75 / 315 m |
| 5 m/s | 3 | 3 s | 45 / 165 / 315 / 1,515 m / 1.515 m |

A periodic alert message adds its full interval in the worst case, not half of it: an assumed 60 s broadcast interval waits 30 s on average but 60 s worst-case, which alone consumes twice the whole post-threshold budget against the assumed 0.5 m/s ramp. During any latency the user also travels while the output is already wrong: in an assumed 30 s, about 42 m at an assumed 1.4 m/s, about 417 m at an assumed 50 km/h and about 2,083 m at an assumed 250 km/h; in an assumed 60 s, about 84 / 833 / 4,167 m.

Mensagem de alerta periódica soma o intervalo inteiro no pior caso, não metade dele: intervalo de difusão assumido de 60 s espera 30 s em média, mas 60 s no pior caso, o que sozinho consome o dobro de todo o orçamento pós-limiar contra a rampa assumida de 0,5 m/s. Durante qualquer latência o usuário também se desloca com a saída já errada: em 30 s assumidos, cerca de 42 m a 1,4 m/s assumidos, cerca de 417 m a 50 km/h assumidos e cerca de 2.083 m a 250 km/h assumidos; em 60 s assumidos, cerca de 84 / 833 / 4.167 m.

Reading: detection performance quoted without its latency chain protects nobody, because the error at alert -- the only error the user experiences -- is set by threshold plus growth during the whole chain. Consequences for the plan: the integrity protocol declares time-to-alert end to end, worst case including the broadcast wait, together with the ramp rates covered; alert cadence is sized from the fastest ramp the promise claims to cover, not from operations convenience; and the pilot injects ramp and step faults and measures threshold-crossing to output-distrusted before any alert limit is published.

Leitura: desempenho de detecção citado sem sua cadeia de latência não protege ninguém, porque o erro no alerta — o único erro que o usuário experimenta — é definido pelo limiar mais o crescimento durante a cadeia inteira. Consequências para o plano: o protocolo de integridade declara o tempo até o alerta de ponta a ponta, no pior caso incluindo a espera de difusão, junto com as taxas de rampa cobertas; a cadência de alerta é dimensionada pela rampa mais rápida que a promessa afirma cobrir, não pela conveniência operacional; e o piloto injeta falhas em rampa e em degrau e mede do cruzamento do limiar até a saída desacreditada antes de publicar qualquer limite de alerta.

## Protection level / Nível de proteção

Exact Gaussian-tail arithmetic under stated premises, not a claim about any real service: bounding the probability that the true error exceeds the stated bound at an assumed integrity risk p needs a multiplier K = Phi^-1(1 - p/2), so the bound the user may trust -- the protection level -- is K times the assumed one-sigma error, not the familiar 95% figure. The service is usable only while the protection level stays below the assumed alert limit, and if the true sigma is larger than the sigma used to size K, the delivered risk grows by orders of magnitude. No value states any real sigma, risk or limit; each layer must declare protection level, alert limit and risk together and overbound its sigma per stratum.

Aritmética exata de cauda gaussiana sob premissas declaradas, não afirmação sobre serviço real algum: limitar a probabilidade de o erro verdadeiro passar do limite declarado a um risco de integridade assumido p pede multiplicador K = Phi^-1(1 - p/2), logo o limite em que o usuário pode confiar — o nível de proteção — é K vezes o erro assumido de um sigma, não o familiar número de 95%. O serviço só é utilizável enquanto o nível de proteção fica abaixo do limite de alerta assumido, e se o sigma verdadeiro for maior que o sigma usado para dimensionar K, o risco entregue cresce ordens de magnitude. Nenhum valor afirma sigma, risco ou limite reais; cada camada deve declarar nível de proteção, limite de alerta e risco juntos e superestimar seu sigma por estrato.

| Assumed integrity risk / Risco de integridade assumido | Multiplier K / Multiplicador K | Protection level at assumed sigma 3 / 5 / 10 m / Nível de proteção a sigma assumido de 3 / 5 / 10 m | Max sigma for assumed alert limit 10 / 30 m / Sigma máximo p/ limite de alerta assumido de 10 / 30 m |
|---:|---:|---:|---:|
| 1e-3 | 3.2905 | 9.87 / 16.45 / 32.91 m | 3.039 / 9.117 m |
| 1e-5 | 4.4172 | 13.25 / 22.09 / 44.17 m | 2.264 / 6.792 m |
| 1e-7 | 5.3267 | 15.98 / 26.63 / 53.27 m | 1.877 / 5.632 m |
| 1e-9 | 6.1094 | 18.33 / 30.55 / 61.09 m | 1.637 / 4.910 m |

At the assumed risk of 1e-7 the protection level is about 2.72 times the 95% figure (K of about 5.3267 against about 1.9600), so an assumed sigma of 5 m that advertises about 9.80 m at 95% only bounds at about 26.63 m -- and against an assumed alert limit of 10 m it is not usable at all, since sigma would have to stay below about 1.877 m. The tail is fragile in the same arithmetic: sized for the assumed 1e-7 risk, a true sigma an assumed 1.25 times the sizing sigma delivers a risk of about 2.03e-5 (about 203 times worse), an assumed 1.5 times delivers about 3.84e-4 (about 3,836 times worse) and an assumed 2 times about 7.74e-3. Accuracy quoted at 95% therefore says almost nothing about the bound a safety user may trust, and a modestly optimistic sigma silently spends the whole integrity budget.

Ao risco assumido de 1e-7 o nível de proteção é cerca de 2,72 vezes o número de 95% (K de cerca de 5,3267 contra cerca de 1,9600), logo sigma assumido de 5 m que anuncia cerca de 9,80 m a 95% só limita em cerca de 26,63 m — e contra limite de alerta assumido de 10 m nem é utilizável, pois o sigma teria de ficar abaixo de cerca de 1,877 m. A cauda é frágil na mesma aritmética: dimensionado para o risco assumido de 1e-7, sigma verdadeiro assumido de 1,25 vez o sigma de dimensionamento entrega risco de cerca de 2,03e-5 (cerca de 203 vezes pior), 1,5 vez assumida entrega cerca de 3,84e-4 (cerca de 3.836 vezes pior) e 2 vezes assumidas cerca de 7,74e-3. Precisão citada a 95% diz, portanto, quase nada sobre o limite em que um usuário de segurança pode confiar, e sigma modestamente otimista gasta em silêncio todo o orçamento de integridade.

Reading: accuracy, protection level and availability are three different numbers, and publishing only the first invites the user to trust a bound nobody computed. Consequences for the plan: every layer and stratum declares sigma, multiplier, protection level, alert limit and integrity risk as one set; sigma is overbounded from measured tails per stratum, never fitted to the comfortable centre; and when the protection level exceeds the alert limit the output is declared unavailable for that use, not merely less accurate.

Leitura: precisão, nível de proteção e disponibilidade são três números diferentes, e publicar só o primeiro convida o usuário a confiar num limite que ninguém calculou. Consequências para o plano: cada camada e estrato declara sigma, multiplicador, nível de proteção, limite de alerta e risco de integridade como um conjunto; o sigma é superestimado a partir das caudas medidas por estrato, nunca ajustado ao centro confortável; e quando o nível de proteção passa do limite de alerta a saída é declarada indisponível para aquele uso, não apenas menos precisa.

## Continuity risk / Risco de continuidade

Exact exponential arithmetic under stated premises, not a claim about any real service: with failures as a Poisson process of assumed mean time between failures, the probability of losing the service at least once during an assumed operation of length T is 1 - exp(-T / MTBF), whatever the steady-state availability MTBF / (MTBF + MTTR) says. Inverting gives the MTBF a stated continuity risk demands, -T / ln(1 - p), about T / p. No value states any real MTBF, repair time or risk; each layer must declare continuity risk per operation length, separately from availability.

Aritmética exponencial exata sob premissas declaradas, não afirmação sobre serviço real algum: com falhas como processo de Poisson de tempo médio entre falhas assumido, a probabilidade de perder o serviço ao menos uma vez numa operação assumida de duração T é 1 − exp(−T/MTBF), diga a disponibilidade estacionária MTBF/(MTBF+MTTR) o que disser. Invertendo, o MTBF que um risco de continuidade declarado exige é −T/ln(1−p), cerca de T/p. Nenhum valor afirma MTBF, reparo ou risco reais; cada camada deve declarar risco de continuidade por duração de operação, separado da disponibilidade.

| Assumed MTBF / MTBF assumido | Availability at assumed 1 h repair / Disponibilidade a reparo assumido de 1 h | Loss probability in assumed operation of 1 / 8 / 24 / 168 h / Probabilidade de perda em operação assumida de 1 / 8 / 24 / 168 h |
|---:|---:|---:|
| 100 h | 99.01% | 0.995% / 7.69% / 21.34% / 81.36% |
| 1,000 h / 1.000 h | 99.90% | 0.100% / 0.797% / 2.37% / 15.46% |
| 10,000 h / 10.000 h | 99.99% | 0.0100% / 0.0800% / 0.240% / 1.666% |
| 100,000 h / 100.000 h | 99.999% | 0.00100% / 0.00800% / 0.0240% / 0.168% |

The assumed 1,000 h MTBF that advertises about 99.90% availability still loses an assumed 24 h operation with probability about 2.37% and an assumed week-long operation with probability about 15.46%. Inverting against assumed continuity risks: an assumed 24 h operation demands MTBF of about 2,388 h at risk 1e-2, about 23,988 h at 1e-3 and about 239,988 h at 1e-4; an assumed 1 h operation at 1e-4 demands about 9,999.5 h. A second independent layer that must also fail inside the same assumed 24 h window (no repair credited inside it) squares the assumed 2.37% to about 0.056%, but an assumed common-cause fraction of 1% of the failure rate floors it near 0.079% and an assumed 10% near 0.29% -- about five times the independent figure, and a floor identical redundancy cannot go below.

O MTBF assumido de 1.000 h que anuncia cerca de 99,90% de disponibilidade ainda perde operação assumida de 24 h com probabilidade de cerca de 2,37% e operação assumida de uma semana com probabilidade de cerca de 15,46%. Invertendo contra riscos de continuidade assumidos: operação assumida de 24 h exige MTBF de cerca de 2.388 h a risco 1e-2, cerca de 23.988 h a 1e-3 e cerca de 239.988 h a 1e-4; operação assumida de 1 h a 1e-4 exige cerca de 9.999,5 h. Segunda camada independente que também precise falhar na mesma janela assumida de 24 h (sem reparo creditado dentro dela) eleva os 2,37% assumidos ao quadrado, cerca de 0,056%, mas fração assumida de causa comum de 1% da taxa de falha impõe piso de cerca de 0,079% e 10% assumidos de cerca de 0,29% — cerca de cinco vezes o número independente, e piso abaixo do qual redundância idêntica não desce.

Reading: availability averages over the year, including the hours nobody is operating; continuity is the risk borne by the operation already under way, and it is set by MTBF against operation length. Consequences for the plan: every layer and operation class declares continuity risk per duration separately from availability, the MTBF that risk demands, and which common causes -- shared power, site, software, spectrum -- the redundancy does and does not cover; the pilot logs interruptions during operations, not only annual uptime, before any continuity figure is published.

Leitura: disponibilidade faz média sobre o ano, incluindo as horas em que ninguém opera; continuidade é o risco de quem já está em operação, definido pelo MTBF contra a duração da operação. Consequências para o plano: cada camada e classe de operação declara risco de continuidade por duração separado da disponibilidade, o MTBF que esse risco exige e quais causas comuns — energia, sítio, software e espectro compartilhados — a redundância cobre e quais não cobre; o piloto registra interrupções durante operações, não só tempo no ar anual, antes de publicar qualquer número de continuidade.

## Correlated layer fusion / Fusão de camadas correlacionadas

Exact two-estimator arithmetic under stated premises, not a claim about any real layer: two unbiased position estimates with assumed sigmas of 10 m and 20 m and assumed error correlation rho -- shared transmitter coordinates, same correction grid, same reflection, same map -- fuse optimally at weight w1 = (sigma2^2 - rho sigma1 sigma2) / (sigma1^2 + sigma2^2 - 2 rho sigma1 sigma2). The textbook inverse-variance weight (0.8 on the better layer here) assumes rho = 0 and claims about 8.94 m whatever rho is. No value states any real sigma or correlation; the pilot must measure cross-correlation between layer pairs per stratum before any fused sigma is published.

Aritmética exata de dois estimadores sob premissas declaradas, não afirmação sobre camada real alguma: duas estimativas de posição não enviesadas com sigmas assumidos de 10 m e 20 m e correlação de erro assumida rho — coordenada de transmissor compartilhada, mesma grade de correção, mesma reflexão, mesmo mapa — fundem otimamente com peso w1 = (sigma2² − rho sigma1 sigma2)/(sigma1² + sigma2² − 2 rho sigma1 sigma2). O peso clássico de variância inversa (0,8 na camada melhor aqui) pressupõe rho = 0 e anuncia cerca de 8,94 m seja rho qual for. Nenhum valor afirma sigma ou correlação reais; o piloto deve medir a correlação cruzada entre pares de camadas por estrato antes de publicar sigma fundido algum.

| Assumed correlation rho / Correlação assumida rho | Optimal weight on 20 m layer / Peso ótimo na camada de 20 m | Optimal fused sigma / Sigma fundido ótimo | Naive fusion actual sigma (claims 8.94 m) / Sigma real da fusão ingênua (anuncia 8,94 m) | Equal 10 m layers fused sigma / Sigma fundido de camadas iguais de 10 m |
|---:|---:|---:|---:|---:|
| 0 | 0.200 | 8.94 m | 8.94 m | 7.07 m |
| 0.3 / 0,3 | 0.105 | 9.79 m | 9.96 m | 8.06 m |
| 0.5 / 0,5 | 0 | 10.00 m / 10,00 m | 10.58 m | 8.66 m |
| 0.8 / 0,8 | -0.333 / −0,333 | 8.94 m | 11.45 m | 9.49 m |
| 0.9 / 0,9 | -0.571 / −0,571 | 7.37 m | 11.73 m | 9.75 m |

Naive fusion stops beating the better assumed 10 m layer alone at assumed rho of about 0.3125 and is worse than it beyond that -- at assumed rho of 0.5 it delivers about 10.58 m while claiming about 8.94 m, an overconfidence factor of about 1.18 in sigma and about 1.40 in variance. The true optimum is no rescue by itself: at assumed rho of 0.5 it assigns the worse layer zero weight (the extra layer adds nothing), and at assumed rho of 0.8 or 0.9 it demands negative weights of about -0.333 or -0.571, subtracting the shared error on paper and the worse layer's bias and model error with it -- an assumed bias b in that layer enters the fused output as about -0.333 b or -0.571 b, sign flipped, so the gain exists only as far as the correlation model and the absence of bias are themselves validated. Equal layers tell the same story without weights: two assumed 10 m layers at assumed rho of 0.9 fuse to about 9.75 m, barely below either alone, not the about 7.07 m independence promises.

A fusão ingênua para de vencer a camada melhor assumida de 10 m sozinha a rho assumido de cerca de 0,3125 e fica pior que ela além disso — a rho assumido de 0,5 entrega cerca de 10,58 m anunciando cerca de 8,94 m, fator de excesso de confiança de cerca de 1,18 em sigma e cerca de 1,40 em variância. O ótimo verdadeiro não salva sozinho: a rho assumido de 0,5 dá peso zero à camada pior (a camada extra não acrescenta nada) e a rho assumido de 0,8 ou 0,9 exige pesos negativos de cerca de −0,333 ou −0,571, subtraindo o erro compartilhado no papel e, junto, o viés e o erro de modelo da camada pior — viés assumido b nela entra na saída fundida como cerca de −0,333 b ou −0,571 b, sinal invertido, logo o ganho existe só até onde o modelo de correlação e a ausência de viés forem eles mesmos validados. Camadas iguais contam a mesma história sem pesos: duas camadas assumidas de 10 m a rho assumido de 0,9 fundem para cerca de 9,75 m, mal abaixo de qualquer uma sozinha, não os cerca de 7,07 m que a independência promete.

Reading: redundancy only buys accuracy to the extent the errors are actually independent, and shared coordinates, grids, reflections and maps make terrestrial layers correlated exactly where they are supposed to back each other up. Consequences for the plan: fusion declares measured cross-correlation per stratum between each pair of layers, the weights used and the fused sigma delivered under that correlation; weights stay inside [0, 1] unless a negative-weight model is validated against bias in the pilot; and no fused sigma is published below what the measured correlation supports.

Leitura: redundância só compra precisão na medida em que os erros são de fato independentes, e coordenadas, grades, reflexões e mapas compartilhados tornam camadas terrestres correlacionadas exatamente onde deveriam se cobrir. Consequências para o plano: a fusão declara a correlação cruzada medida por estrato entre cada par de camadas, os pesos usados e o sigma fundido entregue sob essa correlação; pesos ficam dentro de [0, 1] salvo modelo de peso negativo validado contra viés no piloto; e nenhum sigma fundido é publicado abaixo do que a correlação medida sustenta.

## Antenna lever arm / Braço de alavanca da antena

Exact geometry under stated premises, not a claim about any real device or vehicle: a receiver reports where its antenna is, offset by an assumed lever arm L from the point the user cares about. Uncorrected, that is a bias of exactly L in whatever direction the body faces; rotating the body by an assumed angle moves the reported point by 2 L sin(angle/2), reaching 2L on a half turn, with no radio error at all. Correcting with a heading known only to an assumed error leaves the same formula with that error in place of the rotation. Heading from two antennas obeys the same geometry: differencing two positions of assumed sigma over an assumed baseline B gives heading sigma sqrt(2) sigma / B radians, and once that linearised sigma reaches tens of degrees it means no usable heading, not a large one. No value states any real lever arm, heading or sigma.

Geometria exata sob premissas declaradas, não afirmação sobre aparelho ou veículo real algum: um receptor reporta onde a antena dele está, deslocada por um braço de alavanca assumido L do ponto que interessa ao usuário. Sem correção, isso é viés de exatamente L na direção para onde o corpo aponta; girar o corpo por ângulo assumido move o ponto reportado de 2 L sin(ângulo/2), chegando a 2L numa meia-volta, sem erro de rádio algum. Corrigir com rumo conhecido só até um erro assumido deixa a mesma fórmula com esse erro no lugar da rotação. Rumo por duas antenas obedece à mesma geometria: diferenciar duas posições de sigma assumido sobre base assumida B dá sigma de rumo sqrt(2) sigma / B radianos, e quando esse sigma linearizado chega a dezenas de graus significa rumo inutilizável, não rumo grande. Nenhum valor afirma braço, rumo ou sigma reais.

| Assumed lever arm / Braço assumido | Uncorrected bias / Viés sem correção | Apparent displacement at assumed rotation 10° / 30° / 90° / 180° / Deslocamento aparente a rotação assumida de 10° / 30° / 90° / 180° |
|---:|---:|---:|
| 0.3 m / 0,3 m | 0.3 m / 0,3 m | 0.05 / 0.16 / 0.42 / 0.60 m (0,05 / 0,16 / 0,42 / 0,60 m) |
| 1.5 m / 1,5 m | 1.5 m / 1,5 m | 0.26 / 0.78 / 2.12 / 3.00 m (0,26 / 0,78 / 2,12 / 3,00 m) |
| 5 m | 5 m | 0.87 / 2.59 / 7.07 / 10.00 m (0,87 / 2,59 / 7,07 / 10,00 m) |
| 15 m | 15 m | 2.61 / 7.76 / 21.21 / 30.00 m (2,61 / 7,76 / 21,21 / 30,00 m) |

An assumed 5 m lever arm -- antenna on a roof, reference point at the vehicle centre, say -- already biases every fix by 5 m before any radio error, and a quarter turn swings the reported point by about 7.07 m and a half turn by 10 m, motion the estimator will happily read as travel. Against an assumed 3 m budget for this term alone, the lever arm may be at most about 5.80 m if rotations stay within an assumed 30 degrees, about 2.12 m for a quarter turn and 1.5 m for a half turn; correction does not repeal this, it converts it into a heading requirement, since an assumed 5 m arm corrected with heading wrong by an assumed 30 degrees still leaves about 2.59 m. Two antennas do not rescue a handset: an assumed 0.15 m baseline with assumed 0.1 m sigma per antenna leaves heading sigma of about 54 degrees, and even an assumed 5 m baseline at assumed 1 m sigma leaves about 16.21 degrees; only the assumed 20 m baseline at assumed 0.1 m sigma reaches about 0.41 degrees.

Braço assumido de 5 m — antena no teto, ponto de referência no centro do veículo, por exemplo — já enviesa toda posição em 5 m antes de qualquer erro de rádio, e um quarto de volta balança o ponto reportado em cerca de 7,07 m e uma meia-volta em 10 m, movimento que o estimador lerá de bom grado como deslocamento. Contra orçamento assumido de 3 m só para este termo, o braço pode ter no máximo cerca de 5,80 m se as rotações ficarem dentro de 30 graus assumidos, cerca de 2,12 m para um quarto de volta e 1,5 m para meia-volta; corrigir não revoga isso, converte em exigência de rumo, pois braço assumido de 5 m corrigido com rumo errado em 30 graus assumidos ainda deixa cerca de 2,59 m. Duas antenas não salvam um celular: base assumida de 0,15 m com sigma assumido de 0,1 m por antena deixa sigma de rumo de cerca de 54 graus, e mesmo base assumida de 5 m a sigma assumido de 1 m deixa cerca de 16,21 graus; só a base assumida de 20 m a sigma assumido de 0,1 m chega a cerca de 0,41 grau.

Reading: accuracy describes a point, and the antenna is rarely that point; rotation turns a fixed offset into apparent motion that no amount of radio precision removes, and pilots that park the antenna over the surveyed point measure a geometry users do not have. Consequences for the plan: every layer and device class declares its reference point, lever arm and heading source with heading error; accuracy is quoted for the user's point after lever-arm correction, with the residual from heading error inside the budget; and the pilot rotates the device and vehicle through declared angles instead of only translating them, before any accuracy figure is published.

Leitura: precisão descreve um ponto, e a antena raramente é esse ponto; a rotação transforma deslocamento fixo em movimento aparente que precisão de rádio alguma remove, e pilotos que estacionam a antena sobre o ponto levantado medem uma geometria que o usuário não tem. Consequências para o plano: cada camada e classe de aparelho declara ponto de referência, braço de alavanca e fonte de rumo com erro de rumo; a precisão é cotada para o ponto do usuário após correção do braço, com o resíduo do erro de rumo dentro do orçamento; e o piloto gira aparelho e veículo por ângulos declarados em vez de só transladá-los, antes de publicar qualquer número de precisão.

## Radial error metric / Métrica de erro radial

Exact Rayleigh arithmetic under stated premises, not a claim about any real layer: if the two horizontal error components are independent Gaussians with the same assumed per-axis sigma, the radial error is Rayleigh distributed and each common headline metric is a fixed multiple of that sigma -- mean about 1.2533, median (CEP50) about 1.1774, RMS (DRMS) about 1.4142, P80 about 1.7941, P95 about 2.4477 and 2DRMS about 2.8284. The table reads one assumed 30 m headline under each definition. These conversions hold only under the isotropic Gaussian premise; anisotropic geometry or heavy tails break every factor. No value states any real accuracy.

Aritmética exata de Rayleigh sob premissas declaradas, não afirmação sobre camada real alguma: se as duas componentes horizontais do erro forem gaussianas independentes com o mesmo sigma assumido por eixo, o erro radial segue distribuição de Rayleigh e cada métrica comum de manchete é múltiplo fixo desse sigma — média cerca de 1,2533, mediana (CEP50) cerca de 1,1774, RMS (DRMS) cerca de 1,4142, P80 cerca de 1,7941, P95 cerca de 2,4477 e 2DRMS cerca de 2,8284. A tabela lê uma manchete assumida de 30 m sob cada definição. As conversões valem só sob a premissa gaussiana isotrópica; geometria anisotrópica ou caudas pesadas quebram todos os fatores. Nenhum valor afirma precisão real alguma.

| Assumed 30 m headline means / Manchete assumida de 30 m significa | Implied per-axis sigma / Sigma por eixo implicado | Implied median / Mediana implicada | Implied P80 / P80 implicado | Implied P95 / P95 implicado |
|---|---:|---:|---:|---:|
| Per-axis sigma / Sigma por eixo | 30.00 m / 30,00 m | 35.32 m / 35,32 m | 53.82 m / 53,82 m | 73.43 m / 73,43 m |
| Mean radial / Média radial | 23.94 m / 23,94 m | 28.18 m / 28,18 m | 42.95 m / 42,95 m | 58.59 m / 58,59 m |
| Median (CEP50) / Mediana (CEP50) | 25.48 m / 25,48 m | 30.00 m / 30,00 m | 45.71 m / 45,71 m | 62.37 m / 62,37 m |
| RMS (DRMS) / RMS (DRMS) | 21.21 m / 21,21 m | 24.98 m / 24,98 m | 38.06 m / 38,06 m | 51.92 m / 51,92 m |
| P80 | 16.72 m / 16,72 m | 19.69 m / 19,69 m | 30.00 m / 30,00 m | 40.93 m / 40,93 m |
| P95 | 12.26 m / 12,26 m | 14.43 m / 14,43 m | 21.99 m / 21,99 m | 30.00 m / 30,00 m |
| 2DRMS | 10.61 m / 10,61 m | 12.49 m / 12,49 m | 19.03 m / 19,03 m | 25.96 m / 25,96 m |

The same assumed 30 m headline spans implied P80 from about 19.03 m (2DRMS) to about 53.82 m (per-axis sigma), a factor of about 2.83, before any radio differs. Read as this plan's P80 target, it still implies a median of about 19.69 m and P95 of about 40.93 m -- one fix in twenty beyond about 40.93 m under the premise -- and P80 is about 1.5238 times the median while P95 is about 1.3643 times P80, so quoting the median where the target is P80 understates the target metric by about a third. A radius of one per-axis sigma contains only about 39.35% of fixes, two sigmas about 86.47% and three about 98.89%: the familiar 68% belongs to one dimension, not to a circle.

A mesma manchete assumida de 30 m abrange P80 implicado de cerca de 19,03 m (2DRMS) a cerca de 53,82 m (sigma por eixo), fator de cerca de 2,83, antes de qualquer rádio diferir. Lida como a meta de P80 deste plano, ainda implica mediana de cerca de 19,69 m e P95 de cerca de 40,93 m — uma posição em vinte além de cerca de 40,93 m sob a premissa — e o P80 é cerca de 1,5238 vez a mediana enquanto o P95 é cerca de 1,3643 vez o P80, logo cotar a mediana onde a meta é P80 subestima a métrica da meta em cerca de um terço. Um raio de um sigma por eixo contém só cerca de 39,35% das posições, dois sigmas cerca de 86,47% e três cerca de 98,89%: os familiares 68% pertencem a uma dimensão, não a um círculo.

Reading: accuracy figures from different layers, suppliers and pilots are incomparable until the metric is named, and the conversion table is itself only as good as the isotropic Gaussian premise behind it. Consequences for the plan: every accuracy claim declares metric, percentile, stratum and whether it is empirical or converted under a stated premise; the pilot publishes empirical median, P80 and P95 per stratum from the same fixes; and no layer is declared better than another across different metrics.

Leitura: números de precisão de camadas, fornecedores e pilotos diferentes são incomparáveis até a métrica ser nomeada, e a própria tabela de conversão só vale quanto a premissa gaussiana isotrópica atrás dela. Consequências para o plano: toda afirmação de precisão declara métrica, percentil, estrato e se é empírica ou convertida sob premissa declarada; o piloto publica mediana, P80 e P95 empíricos por estrato a partir das mesmas posições; e nenhuma camada é declarada melhor que outra entre métricas diferentes.

## Conditional accuracy / Precisão condicional

Exact arithmetic under stated premises, not a claim about any real layer: radial error given a fix is Rayleigh with assumed per-axis sigma of 10 m, and an assumed fraction p of attempts produce no fix at all. A percentile over successful fixes only is conditional; the unconditional percentile over all attempts needs the conditional CDF to reach q/p, and the service figure is the joint probability p * F(30 m) of a fix within the assumed 30 m target radius. No value states any real fix rate or sigma.

Aritmética exata sob premissas declaradas, não afirmação sobre camada real alguma: o erro radial quando há posição é Rayleigh com sigma assumido de 10 m por eixo, e fração assumida p das tentativas não produz posição alguma. Percentil só sobre posições obtidas é condicional; o percentil incondicional sobre todas as tentativas exige que a CDF condicional chegue a q/p, e o número de serviço é a probabilidade conjunta p * F(30 m) de posição dentro do raio-alvo assumido de 30 m. Nenhum valor afirma taxa de obtenção ou sigma reais.

| Assumed fix probability p / Probabilidade assumida de posição p | Conditional P80 / P80 condicional | Unconditional median / Mediana incondicional | Unconditional P80 / P80 incondicional | P(fix within assumed 30 m) / P(posição dentro de 30 m assumidos) | No-fix hours/year / Horas/ano sem posição |
|---:|---:|---:|---:|---:|---:|
| 1.00 / 1,00 | 17.94 m / 17,94 m | 11.77 m / 11,77 m | 17.94 m / 17,94 m | 98.89% / 98,89% | 0 |
| 0.99 / 0,99 | 17.94 m / 17,94 m | 11.86 m / 11,86 m | 18.17 m / 18,17 m | 97.90% / 97,90% | 87.6 / 87,6 |
| 0.95 / 0,95 | 17.94 m / 17,94 m | 12.22 m / 12,22 m | 19.21 m / 19,21 m | 93.94% / 93,94% | 438 |
| 0.90 / 0,90 | 17.94 m / 17,94 m | 12.74 m / 12,74 m | 20.96 m / 20,96 m | 89.00% / 89,00% | 876 |
| 0.85 / 0,85 | 17.94 m / 17,94 m | 13.32 m / 13,32 m | 23.80 m / 23,80 m | 84.06% / 84,06% | 1,314 / 1.314 |
| 0.80 / 0,80 | 17.94 m / 17,94 m | 14.01 m / 14,01 m | does not exist / não existe | 79.11% / 79,11% | 1,752 / 1.752 |
| 0.70 / 0,70 | 17.94 m / 17,94 m | 15.83 m / 15,83 m | does not exist / não existe | 69.22% / 69,22% | 2,628 / 2.628 |

The conditional P80 never moves as the assumed fix rate falls -- about 17.94 m at every p in the table -- while the unconditional P80 inflates from about 17.94 m to about 23.80 m at assumed p of 0.85 and stops existing at p of 0.80 or below: no radius contains 80% of attempts when 20% of them have no fix. Even the joint service figure separates layers the conditional figure cannot: at assumed p of 0.90 only about 89.00% of attempts yield a fix within the assumed 30 m, with an assumed 876 h/year of no fix, and an unconditional P80 within that radius needs p of at least about 0.809 at this assumed sigma. A layer that refuses hard places therefore looks better conditionally precisely by failing more.

O P80 condicional nunca se move quando a taxa assumida de obtenção cai — cerca de 17,94 m em todo p da tabela — enquanto o P80 incondicional infla de cerca de 17,94 m para cerca de 23,80 m a p assumido de 0,85 e deixa de existir a p de 0,80 ou menos: raio algum contém 80% das tentativas quando 20% delas não têm posição. Até o número conjunto de serviço separa camadas que o condicional não separa: a p assumido de 0,90 só cerca de 89,00% das tentativas geram posição dentro dos 30 m assumidos, com 876 h/ano assumidas sem posição, e P80 incondicional dentro desse raio exige p de pelo menos cerca de 0,809 nesse sigma assumido. Camada que recusa lugares difíceis parece melhor condicionalmente justamente por falhar mais.

Reading: accuracy and availability are one service figure, not two independent headlines, and the denominator decides which layer wins. Consequences for the plan: every percentile declares whether its denominator is all attempts or successful fixes only; fix rate per stratum is published beside each percentile; the plan target is read as unconditional over declared attempts; and the pilot keeps no-fix attempts in the sample with their stratum and cause, never discarding them before the percentile.

Leitura: precisão e disponibilidade são um número de serviço só, não duas manchetes independentes, e o denominador decide qual camada vence. Consequências para o plano: todo percentil declara se o denominador é todas as tentativas ou só posições obtidas; a taxa de obtenção por estrato é publicada junto de cada percentil; a meta do plano é lida como incondicional sobre tentativas declaradas; e o piloto mantém tentativas sem posição na amostra, com estrato e causa, nunca as descartando antes do percentil.

## Stratified aggregation / Agregação estratificada

Exact arithmetic under stated premises, not a claim about any real layer: layer A beats layer B in every assumed stratum (success within target 95% vs 90% easy, 60% vs 50% hard; assumed mean error 10 m vs 12 m easy, 40 m vs 45 m hard), but the assumed samples have opposite mixes -- A: 100 easy / 900 hard attempts; B: 900 easy / 100 hard. No value states any real rate, count or error.

Aritmética exata sob premissas declaradas, não afirmação sobre camada real alguma: a camada A vence a camada B em todo estrato assumido (sucesso dentro da meta de 95% contra 90% no fácil, 60% contra 50% no difícil; erro médio assumido de 10 m contra 12 m no fácil, 40 m contra 45 m no difícil), mas as amostras assumidas têm misturas opostas — A: 100 tentativas fáceis / 900 difíceis; B: 900 fáceis / 100 difíceis. Nenhum valor afirma taxa, contagem ou erro reais.

| Figure / Número | Layer A / Camada A | Layer B / Camada B |
|---|---:|---:|
| Easy stratum success / Sucesso no estrato fácil | 95.0% / 95,0% | 90.0% / 90,0% |
| Hard stratum success / Sucesso no estrato difícil | 60.0% / 60,0% | 50.0% / 50,0% |
| Pooled success / Sucesso agrupado | 63.5% / 63,5% | 86.0% / 86,0% |
| Pooled assumed mean error / Erro médio assumido agrupado | 37.0 m / 37,0 m | 15.3 m / 15,3 m |
| Standardised success (assumed 50/50) / Sucesso padronizado (50/50 assumido) | 77.5% / 77,5% | 70.0% / 70,0% |
| Standardised assumed mean error / Erro médio assumido padronizado | 25.0 m / 25,0 m | 28.5 m / 28,5 m |

A wins every stratum yet loses pooled by about 22.5 percentage points, because pooling weights each stratum by how much of it each layer happened to measure. Under any common mix A leads by 5 to 10 percentage points, and at assumed 50/50 weights by about 7.5 points; A would need an assumed easy share above about 74.3% merely to tie B's pooled figure, without improving anywhere. A pilot that oversamples easy capitals for one layer and hard peripheries or rural areas for another manufactures its winner before any radio is switched on.

A vence todo estrato e ainda assim perde o agrupado por cerca de 22,5 pontos percentuais, porque agrupar pesa cada estrato pelo quanto dele cada camada por acaso mediu. Sob qualquer mistura comum A lidera por 5 a 10 pontos percentuais, e a pesos assumidos de 50/50 por cerca de 7,5 pontos; A precisaria de participação assumida do estrato fácil acima de cerca de 74,3% só para empatar o agrupado de B, sem melhorar em lugar algum. Piloto que sobreamostra capitais fáceis para uma camada e periferias ou áreas rurais difíceis para outra fabrica o vencedor antes de qualquer rádio ser ligado.

Reading: a pooled national figure is a statement about the sample mix as much as about the layer. Consequences for the plan: every pilot result publishes rate, count and percentiles per stratum; any pooled figure declares its weights; layers are compared under pre-registered common weights (population, territory or operations, declared); and changing the mix between rounds is reported as a mix change, never as performance change.

Leitura: número nacional agrupado é afirmação sobre a mistura da amostra tanto quanto sobre a camada. Consequências para o plano: todo resultado de piloto publica taxa, contagem e percentis por estrato; todo número agrupado declara seus pesos; camadas são comparadas sob pesos comuns pré-registrados (população, território ou operação, declarados); e mudar a mistura entre rodadas é reportado como mudança de mistura, nunca como mudança de desempenho.

## Winner's curse / Maldição do vencedor

Premises (assumed, not measured): every candidate site/configuration
has the same assumed true mean error of 20 m; each pilot estimate is
independent normal with assumed sigma 3 m; assumed threshold 15 m.
Exact normal order statistics (deterministic quadrature). No value
states any real error, sigma, count or threshold.

Premissas (assumidas, não medidas): todo sítio/configuração candidato
tem o mesmo erro médio verdadeiro assumido de 20 m; cada estimativa de
piloto é normal independente com sigma assumido de 3 m; limiar assumido
de 15 m. Estatística de ordem normal exata (quadratura determinística).
Nenhum valor afirma erro, sigma, contagem ou limiar reais.

| Assumed candidates / Candidatos assumidos | Expected best estimate / Melhor estimativa esperada (m) | Apparent gain / Ganho aparente (m) | Expected replication / Replicação esperada (m) | P(at least one below 15 m) / P(pelo menos um abaixo de 15 m) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 20.00 | 0.00 | 20.00 | 4.78% |
| 2 | 18.31 | 1.69 | 20.00 | 9.33% |
| 5 | 16.51 | 3.49 | 20.00 | 21.72% |
| 10 | 15.38 | 4.62 | 20.00 | 38.72% |
| 20 | 14.40 | 5.60 | 20.00 | 62.45% |
| 50 | 13.25 | 6.75 | 20.00 | 91.36% |
| 100 | 12.48 | 7.52 | 20.00 | 99.25% |

Because all assumed candidates are equally good in truth, the entire
apparent gain of the selected winner is selection: an independent
replication is expected back at 20 m. Real candidates differ, so part
of a winner's edge can be real -- but the selection component is
always present, grows with the number tried and with estimate noise,
and is invisible in the winner's own pilot number.

Como todos os candidatos assumidos são igualmente bons de verdade,
todo o ganho aparente do vencedor selecionado é seleção: a replicação
independente é esperada de volta em 20 m. Candidatos reais diferem,
então parte da vantagem de um vencedor pode ser real — mas o
componente de seleção está sempre presente, cresce com o número de
tentativas e com o ruído da estimativa, e é invisível no número do
próprio piloto do vencedor.

Reading: the best pilot result is a statement about the search as
much as about the layer. Consequences for the plan: every pilot
declares how many candidates, sites and configurations were tried;
the selection criterion is pre-registered; and the winner is
confirmed on new, independent data (sites or a period not used for
selection) before its number is announced or budgeted.

Leitura: o melhor resultado de piloto é afirmação sobre a busca tanto
quanto sobre a camada. Consequências para o plano: todo piloto declara
quantos candidatos, sítios e configurações foram tentados; o critério
de seleção é pré-registrado; e o vencedor é confirmado em dados novos
e independentes (sítios ou período não usados na seleção) antes de seu
número ser anunciado ou orçado.

## Regression to the mean / Regressão à média

Premises (assumed, not measured): true site mean errors vary around
an assumed population mean of 20 m with assumed between-site sigma
5 m; each measurement campaign adds independent noise with an assumed
within-campaign sigma; sites are flagged at or above an assumed
30 m threshold; one flagged site is observed at an assumed 35 m;
an assumed true intervention gain is 2 m. Exact normal-normal
arithmetic. No value states any real error, sigma or threshold.

Premissas (assumidas, não medidas): erros médios verdadeiros dos
sítios variam em torno de média populacional assumida de 20 m, com
sigma assumido entre sítios de 5 m; cada campanha de medição soma
ruído independente com sigma assumido dentro da campanha; sítios são
sinalizados a partir de limiar assumido de 30 m; um sítio sinalizado
é observado a 35 m assumidos; ganho verdadeiro assumido de uma
intervenção é de 2 m. Aritmética normal-normal exata. Nenhum valor
afirma erro, sigma ou limiar reais.

| Assumed within-campaign sigma / Sigma assumido da campanha (m) | Reliability / Confiabilidade | Expected retest of 35 m site / Reteste esperado do sítio a 35 m (m) | Flagged share / Fração sinalizada | Mean observed flagged / Média observada sinalizada (m) | Mean retest flagged / Média de reteste sinalizada (m) | Apparent gain, no intervention / Ganho aparente, sem intervenção (m) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2.5 | 0.800 | 32.00 | 3.68% | 32.23 | 29.78 | 2.45 |
| 5.0 | 0.500 | 27.50 | 7.87% | 33.19 | 26.60 | 6.60 |
| 7.5 | 0.308 | 24.62 | 13.36% | 34.54 | 24.47 | 10.07 |
| 10.0 | 0.200 | 23.00 | 18.55% | 36.11 | 23.22 | 12.89 |

Part of an extreme observation is campaign noise that does not
repeat, so flagged worst sites improve on retest even if nothing is
done, and best sites symmetrically look worse. At assumed
within-campaign sigma 5 m the flagged group gains about 6.60 m
(about 19.9%) for free; adding an assumed true intervention gain of
2 m would be reported before/after as about 8.60 m, overstating the
intervention about 4.3-fold -- and the noisier the campaign, the
larger the free gain and the overstatement.

Parte de uma observação extrema é ruído de campanha que não se
repete, então os piores sítios sinalizados melhoram no reteste mesmo
sem fazer nada, e os melhores simetricamente parecem piorar. Com
sigma assumido de campanha de 5 m, o grupo sinalizado ganha cerca de
6,60 m (cerca de 19,9%) de graça; somar ganho verdadeiro assumido de
intervenção de 2 m seria reportado em antes/depois como cerca de
8,60 m, superestimando a intervenção cerca de 4,3 vezes — e quanto
mais ruidosa a campanha, maior o ganho grátis e a superestimação.

Reading: a before/after comparison on sites selected for being
extreme measures selection as much as intervention. Consequences for
the plan: remediation of flagged sites is evaluated against a
control group flagged by the same rule and remeasured in the same
period without the intervention (or with delayed intervention), the
reliability of the campaign (between-site vs within-campaign
variance) is published, and expected regression is subtracted or
designed out before any gain is announced or paid for.

Leitura: comparação antes/depois em sítios selecionados por serem
extremos mede a seleção tanto quanto a intervenção. Consequências
para o plano: a remediação de sítios sinalizados é avaliada contra
grupo de controle sinalizado pela mesma regra e remedido no mesmo
período sem a intervenção (ou com intervenção atrasada), a
confiabilidade da campanha (variância entre sítios × dentro da
campanha) é publicada, e a regressão esperada é subtraída ou
eliminada pelo desenho antes de qualquer ganho ser anunciado ou pago.

## Alert base rate / Taxa-base do alerta

Premises (assumed, not measured): an integrity monitor catches an
assumed 99% of faulty epochs (sensitivity) and false-alarms on an
assumed share of healthy epochs; fault prevalence per epoch is
assumed; one epoch per second is assumed for the per-day column.
Exact Bayes arithmetic: the share of true alerts is sensitivity
times prevalence over sensitivity times prevalence plus
false-alarm rate times one minus prevalence. No value states any
real prevalence, sensitivity or false-alarm rate.

Premissas (assumidas, não medidas): um monitor de integridade pega
99% assumidos das épocas com falha (sensibilidade) e alarma falso
numa fração assumida das épocas saudáveis; a prevalência de falha
por época é assumida; uma época por segundo é assumida para a
coluna por dia. Aritmética de Bayes exata: a fração de alertas
verdadeiros é sensibilidade vezes prevalência sobre sensibilidade
vezes prevalência mais taxa de alarme falso vezes um menos
prevalência. Nenhum valor afirma prevalência, sensibilidade ou
taxa reais.

| Assumed false-alarm rate / Taxa assumida de alarme falso | False alerts per receiver-day / Alarmes falsos por receptor-dia | True alerts at prevalence 0.1% / Alertas verdadeiros a prevalência de 0,1% | at 0.01% / a 0,01% | at 0.001% / a 0,001% | at 0.0001% / a 0,0001% |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.1% | 86.4 | 49.8% | 9.0% | 0.98% | 0.099% |
| 0.01% | 8.64 | 90.8% | 49.8% | 9.0% | 0.98% |
| 0.001% | 0.864 | 99.0% | 90.8% | 49.7% | 9.0% |

The detector did not change across a row; only how rare faults are
did. At an assumed false-alarm rate of 0.1% and assumed prevalence
of 0.0001% there are about 1,010 false alerts per true one, and
about 86.4 false alerts per receiver-day at one assumed epoch per
second -- an alert stream operators learn to ignore. Holding half
of alerts true requires the false-alarm rate at or below about the
prevalence itself (at assumed prevalence 0.001%, at most about
0.00099%); nine true alerts in ten require about nine times lower
(about 0.00011%).

O detector não mudou ao longo de uma linha; só mudou o quão raras
as falhas são. Com taxa assumida de alarme falso de 0,1% e
prevalência assumida de 0,0001% há cerca de 1.010 alarmes falsos
por alerta verdadeiro, e cerca de 86,4 alarmes falsos por
receptor-dia a uma época assumida por segundo — um fluxo de
alertas que o operador aprende a ignorar. Manter metade dos
alertas verdadeira exige taxa de alarme falso no máximo da ordem
da própria prevalência (a prevalência assumida de 0,001%, no
máximo cerca de 0,00099%); nove alertas verdadeiros em dez exigem
cerca de nove vezes menor (cerca de 0,00011%).

Reading: sensitivity and false-alarm rate do not state what an
alert means; prevalence decides that. Consequences for the plan:
every integrity threshold declares the assumed fault prevalence
per stratum, the expected share of true alerts and false alerts
per receiver-day at the operating epoch rate, and alert fatigue
(operators ignoring or disabling alerts) is measured in pilots as
an integrity outcome, not treated as noise.

Leitura: sensibilidade e taxa de alarme falso não dizem o que um
alerta significa; a prevalência decide isso. Consequências para o
plano: todo limiar de integridade declara a prevalência de falha
assumida por estrato, a fração esperada de alertas verdadeiros e
os alarmes falsos por receptor-dia na taxa de épocas de operação,
e a fadiga de alerta (operador ignorando ou desligando alertas) é
medida nos pilotos como desfecho de integridade, não tratada como
ruído.

## Sequential peeking / Parada opcional

Premises (assumed, not measured): each interim look at a pilot
tests at assumed significance alpha of 5%, and the independent-looks
column prices the chance of at least one false pass in k looks as
1 - (1 - alpha)^k. Real cumulative looks are correlated, so their
true inflation sits between alpha and that column -- above alpha
either way. The Bonferroni columns price holding the family-wise
rate at alpha by testing each look at alpha/k, as a sample-size
factor at assumed 80% power for a two-sided normal test. No value
states any real pilot result.

Premissas (assumidas, não medidas): cada olhada intermediária num
piloto testa a significância assumida alfa de 5%, e a coluna de
olhadas independentes precifica a chance de pelo menos uma
aprovação falsa em k olhadas como 1 - (1 - alfa)^k. Olhadas
acumuladas reais são correlacionadas, logo a inflação verdadeira
fica entre alfa e essa coluna — acima de alfa de qualquer forma.
As colunas de Bonferroni precificam segurar a taxa familiar em
alfa testando cada olhada a alfa/k, como fator de tamanho de
amostra a poder assumido de 80% para teste normal bilateral.
Nenhum valor afirma resultado de piloto real.

| Assumed looks / Olhadas assumidas | False-pass probability, independent looks / Probabilidade de aprovação falsa, olhadas independentes | Bonferroni alpha per look / Alfa de Bonferroni por olhada | Sample factor / Fator de amostra |
| ---: | ---: | ---: | ---: |
| 1 | 5.0% | 0.05 | 1.00 |
| 2 | 9.8% | 0.025 | 1.21 |
| 5 | 22.6% | 0.01 | 1.49 |
| 10 | 40.1% | 0.005 | 1.70 |
| 20 | 64.2% | 0.0025 | 1.90 |
| 50 | 92.3% | 0.001 | 2.18 |

Checking weekly and stopping at the first pass is not a 5% test:
ten assumed independent looks already carry about a 40.1% chance
of at least one false pass, and fifty about 92.3%, with no change
in the system under test. Correlation between cumulative looks
softens the number but never restores alpha, and the correction is
not free -- holding the family-wise rate at an assumed 5% costs
about 1.70 times the sample at ten looks.

Olhar toda semana e parar na primeira aprovação não é um teste de
5%: dez olhadas independentes assumidas já carregam cerca de
40,1% de chance de pelo menos uma aprovação falsa, e cinquenta
cerca de 92,3%, sem o sistema testado mudar. A correlação entre
olhadas acumuladas amacia o número mas nunca restaura o alfa, e a
correção não é grátis — segurar a taxa familiar em 5% assumidos
custa cerca de 1,70 vez a amostra com dez olhadas.

Reading: an interim look is a statistical decision, not free
information. Consequences for the plan: every pilot pre-registers
the number and timing of interim looks, the stopping rule and the
significance spending before the first collection; interim results
without that rule are declared exploration, never an advancement
criterion, and stopping early for success without correction
counts as approval not demonstrated.

Leitura: olhada intermediária é decisão estatística, não
informação grátis. Consequências para o plano: todo piloto
pré-registra número e momento das olhadas intermediárias, regra de
parada e gasto de significância antes da primeira coleta;
resultado intermediário sem essa regra é exploração declarada,
nunca critério de avanço, e parar cedo por sucesso sem correção
conta como aprovação não demonstrada.

## Empirical percentile uncertainty / Incerteza do percentil empírico

Premises (assumed, not measured): for a true percentile p and n
independent assumed samples, the number of samples above the true
percentile is binomial with mean n(1-p). The chance that no sample
exceeds it -- the sample maximum below the true percentile -- is
p^n, and the relative standard deviation of the exceedance count
is sqrt(p / (n(1-p))). No value states any real error distribution
or pilot size.

Premissas (assumidas, não medidas): para um percentil verdadeiro p
e n amostras assumidas independentes, o número de amostras acima
do percentil verdadeiro é binomial com média n(1-p). A chance de
nenhuma amostra passar dele — o máximo amostral abaixo do
percentil verdadeiro — é p^n, e o desvio-padrão relativo da
contagem de excedências é sqrt(p / (n(1-p))). Nenhum valor afirma
distribuição de erro ou tamanho de piloto reais.

| Assumed percentile / Percentil assumido | Assumed samples / Amostras assumidas | Chance no sample exceeds it / Chance de nenhuma amostra passar | Expected above / Esperadas acima | Relative SD of exceedance count / DP relativo da contagem |
| ---: | ---: | ---: | ---: | ---: |
| P80 | 20 | 1.2% | 4 | 44.7% |
| P80 | 100 | ~0% | 20 | 20.0% |
| P95 | 20 | 35.8% | 1 | 97.5% |
| P95 | 50 | 7.7% | 2.5 | 61.6% |
| P95 | 100 | 0.6% | 5 | 43.6% |
| P95 | 300 | ~0% | 15 | 25.2% |
| P99 | 100 | 36.6% | 1 | 99.5% |
| P99 | 300 | 4.9% | 3 | 57.5% |
| P99 | 1000 | ~0% | 10 | 31.5% |

A P95 read off 20 assumed samples is mostly the largest one or two
observations: about 35.8% of such pilots never sample above the
true P95 at all, and a P99 from 100 assumed samples misses it
about 36.6% of the time. Merely for the sample maximum to bound
the percentile at assumed 95% confidence takes at least 14
samples for the P80, 59 for the P95 and 299 for the P99.

Um P95 lido de 20 amostras assumidas é quase só a maior observação
ou as duas maiores: cerca de 35,8% desses pilotos nunca amostram
acima do P95 verdadeiro, e um P99 de 100 amostras assumidas o
perde cerca de 36,6% das vezes. Só para o máximo amostral limitar
o percentil com confiança assumida de 95% são necessárias pelo
menos 14 amostras para o P80, 59 para o P95 e 299 para o P99.

Reading: a percentile without its exceedance count is a small
number wearing a precise costume. Consequences for the plan:
every published percentile declares n per stratum, expected and
observed samples above it and a confidence interval; a percentile
whose exceedance count is too small is declared exploration,
never an advancement criterion.

Leitura: percentil sem a contagem de excedências é número pequeno
vestido de precisão. Consequências para o plano: todo percentil
publicado declara n por estrato, amostras esperadas e observadas
acima dele e intervalo de confiança; percentil com contagem de
excedência pequena demais é exploração declarada, nunca critério
de avanço.

## Outlier trimming before percentiles / Corte de outliers antes dos percentis

Premises (assumed, not measured): radial error is Rayleigh with an
assumed sigma of 10 m per axis. Removing the largest assumed
fraction f of errors before computing a percentile makes the
reported percentile q of the trimmed sample equal the true
percentile q(1-f), and the removed tail carries a share
f(1 - ln f) of the mean squared error. No value states any real
error distribution or exclusion rate.

Premissas (assumidas, não medidas): o erro radial é Rayleigh com
sigma assumido de 10 m por eixo. Remover a maior fração assumida f
dos erros antes de calcular um percentil faz o percentil reportado
q da amostra cortada ser o percentil verdadeiro q(1-f), e a cauda
removida carrega uma parcela f(1 - ln f) do erro quadrático médio.
Nenhum valor afirma distribuição de erro ou taxa de exclusão reais.

| Assumed trimmed fraction / Fração cortada assumida | Trim gate / Portão de corte | Reported P80 = true / P80 reportado = verdadeiro | Reported P95 = true / P95 reportado = verdadeiro | Trimmed mean / Média cortada | Mean-square share removed / Parcela do erro quadrático removida |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | -- | P80, 17.94 m | P95, 24.48 m | 12.53 m | 0% |
| 1% | 30.35 m | P79.2, 17.72 m | P94.05, 23.76 m | 12.32 m | 5.6% |
| 5% | 24.48 m | P76, 16.89 m | P90.25, 21.58 m | 11.72 m | 20.0% |
| 10% | 21.46 m | P72, 15.96 m | P85.5, 19.65 m | 11.10 m | 33.0% |
| 20% | 17.94 m | P64, 14.29 m | P76, 16.89 m | 10.04 m | 52.2% |

Trimming the largest assumed 5% already turns a reported P95 into
the true P90.25 and removes about 20.0% of the mean squared error;
trimming an assumed 20% makes the reported P95 the true P76. A
fixed gate is the same trim under another name: discarding errors
above an assumed 30 m removes about 1.11% of samples in this model
and lowers the reported P95 to about 23.68 m.

Cortar os maiores 5% assumidos já transforma um P95 reportado no
P90,25 verdadeiro e remove cerca de 20,0% do erro quadrático
médio; cortar 20% assumidos faz o P95 reportado ser o P76
verdadeiro. Portão fixo é o mesmo corte com outro nome: descartar
erros acima de 30 m assumidos remove cerca de 1,11% das amostras
neste modelo e rebaixa o P95 reportado para cerca de 23,68 m.

Reading: a percentile after trimming, alone, is the hidden tail
dressed as precision. Consequences for the plan: every pilot
exclusion is pre-registered and valid only for documented
instrument failure independent of error magnitude, and every
published percentile declares how many samples were removed, under
which rule, with raw and trimmed values side by side.

Leitura: percentil depois do corte, sozinho, é a cauda escondida
vestida de precisão. Consequências para o plano: toda exclusão de
piloto é pré-registrada e só vale por falha de instrumento
documentada e independente da magnitude do erro, e todo percentil
publicado declara quantas amostras foram removidas, por qual
regra, com valores bruto e cortado lado a lado.

## Uncertainty calibration / Calibração da incerteza reportada

Premises (assumed, not measured): radial error is Rayleigh and the
reported per-axis sigma is an assumed 10 m, so the nominal 80/95/99%
circles have radii of about 17.94/24.48/30.35 m. If the true sigma
is k times the reported one, the same circle actually covers
1-(1-q)^(1/k^2). No value states any real reported or true sigma.

Premissas (assumidas, não medidas): o erro radial é Rayleigh e o
sigma reportado por eixo é de 10 m assumidos, logo os círculos
nominais de 80/95/99% têm raios de cerca de 17,94/24,48/30,35 m.
Se o sigma verdadeiro é k vezes o reportado, o mesmo círculo cobre
de fato 1-(1-q)^(1/k^2). Nenhum valor afirma sigma reportado ou
verdadeiro reais.

| Assumed true/reported sigma / Sigma verdadeiro/reportado assumido | Nominal 80% actually covers / Nominal 80% cobre de fato | Nominal 95% actually covers / Nominal 95% cobre de fato | Nominal 99% actually covers / Nominal 99% cobre de fato | Radius for true 95% / Raio para 95% de fato |
| ---: | ---: | ---: | ---: | ---: |
| 0.8 | 91.9% | 99.1% | 99.9% | 19.58 m |
| 1.0 | 80.0% | 95.0% | 99.0% | 24.48 m |
| 1.1 | 73.6% | 91.6% | 97.8% | 26.93 m |
| 1.25 | 64.3% | 85.3% | 94.8% | 30.60 m |
| 1.5 | 51.1% | 73.6% | 87.1% | 36.72 m |
| 2.0 | 33.1% | 52.7% | 68.4% | 48.95 m |

Coverage collapses faster than intuition because the ratio enters
squared: a true sigma only an assumed 10% above the reported one
already turns a nominal 95% circle into about 91.6%, an assumed
1.5x into about 73.6% and an assumed 2x into about 52.7% -- a coin
flip wearing a 95% label. Restoring nominal coverage requires
multiplying the reported radius by k itself, and verifying a 95%
coverage claim to within an assumed 2 percentage points at assumed
95% confidence takes about 457 independent samples per stratum
(about 1,825 for 1 point).

A cobertura desaba mais rápido que a intuição porque a razão entra
ao quadrado: sigma verdadeiro só 10% assumidos acima do reportado
já transforma um círculo nominal de 95% em cerca de 91,6%, 1,5x
assumido em cerca de 73,6% e 2x assumido em cerca de 52,7% -- cara
ou coroa com rótulo de 95%. Restaurar a cobertura nominal exige
multiplicar o raio reportado pelo próprio k, e verificar uma
afirmação de cobertura de 95% dentro de 2 pontos percentuais
assumidos com confiança assumida de 95% pede cerca de 457 amostras
independentes por estrato (cerca de 1.825 para 1 ponto).

Reading: an uncertainty radius without measured coverage is a
label, not a guarantee. Consequences for the plan: every published
uncertainty circle or ellipse declares nominal coverage and the
measured coverage against independent ground truth per stratum,
with the inflation factor applied when measured coverage falls
short; a receiver that cannot show its coverage calibration does
not publish a 95% radius.

Leitura: raio de incerteza sem cobertura medida é rótulo, não
garantia. Consequências para o plano: todo círculo ou elipse de
incerteza publicado declara a cobertura nominal e a cobertura
medida contra verdade de campo independente por estrato, com o
fator de inflação aplicado quando a cobertura medida fica aquém;
receptor que não mostra sua calibração de cobertura não publica
raio de 95%.

## Anisotropic uncertainty ellipse / Elipse de incerteza anisotrópica

Premises (assumed, not measured): horizontal error is a zero-mean
two-dimensional Gaussian held at a fixed assumed radial RMS of
about 14.14 m (the isotropic case is sigma 10 m per axis) while
the assumed axis ratio sigma_minor/sigma_major varies. The 95%
ellipse semi-axes are sigma*sqrt(-2 ln 0.05) per axis; coverage
of a circle is the angular average of
1-exp(-R^2/(2 sigma(theta)^2)), integrated deterministically,
and the circular radius containing 95% is found by bisection.
No value states any real geometry or accuracy.

Premissas (assumidas, não medidas): o erro horizontal é gaussiano
bidimensional de média zero, mantido em RMS radial assumido fixo
de cerca de 14,14 m (o caso isotrópico é sigma de 10 m por eixo),
enquanto a razão de eixos assumida sigma_menor/sigma_maior varia.
Os semieixos da elipse de 95% são sigma*sqrt(-2 ln 0,05) por eixo;
a cobertura de um círculo é a média angular de
1-exp(-R^2/(2 sigma(theta)^2)), integrada deterministicamente, e
o raio circular que contém 95% é achado por bisseção. Nenhum
valor afirma geometria ou precisão reais.

| Assumed axis ratio / Razão de eixos assumida | Sigma major / Sigma maior | Sigma minor / Sigma menor | Ellipse 95% semi-major / Semieixo maior 95% | Ellipse 95% semi-minor / Semieixo menor 95% | Circle radius containing 95% / Raio circular com 95% | P(major component beyond isotropic radius) / P(componente maior além do raio isotrópico) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.0 | 10.00 m | 10.00 m | 24.48 m | 24.48 m | 24.48 m | 1.44% |
| 0.7 | 11.59 m | 8.11 m | 28.36 m | 19.85 m | 24.11 m | 3.46% |
| 0.5 | 12.65 m | 6.32 m | 30.96 m | 15.48 m | 23.20 m | 5.30% |
| 0.25 | 13.72 m | 3.43 m | 33.58 m | 8.40 m | 19.96 m | 7.44% |
| 0.1 | 14.07 m | 1.41 m | 34.44 m | 3.44 m | 13.91 m | 8.20% |

Elongating at fixed radial RMS makes the circular 95% radius
shrink -- most directions improve -- while the weak direction
gets worse: at an assumed ratio of 0.1 the published circle could
honestly read about 13.91 m while the 95% semi-major axis is
about 34.44 m, and the major-axis component alone exceeds the
isotropic nominal radius of about 24.48 m about 8.20% of the
time, against about 1.44% isotropically.

Alongar com RMS radial fixo faz o raio circular de 95% encolher
-- a maioria das direções melhora -- enquanto a direção fraca
piora: a razão assumida de 0,1 o círculo publicado poderia ler
honestamente cerca de 13,91 m enquanto o semieixo maior de 95%
é cerca de 34,44 m, e só a componente no eixo maior passa do
raio isotrópico nominal de cerca de 24,48 m cerca de 8,20% das
vezes, contra cerca de 1,44% no caso isotrópico.

Reading: a circular radius is the average of directions dressed
as a guarantee for the worst one. Consequences for the plan:
every published uncertainty declares semi-major and semi-minor
axes, major-axis orientation and axis ratio per stratum, and a
corridor, road or safety-margin criterion is evaluated in the
direction that matters, inheriting the semi-major axis when
aligned with the weak axis.

Leitura: raio circular é a média das direções vestida de
garantia para a pior. Consequências para o plano: toda incerteza
publicada declara semieixos maior e menor, orientação do eixo
maior e razão de eixos por estrato, e critério de corredor, via
ou margem de segurança é avaliado na direção que importa,
herdando o semieixo maior quando alinhado ao eixo fraco.

## Systematic bias / Viés sistemático

Premises (assumed, not measured): horizontal error is Gaussian
with an assumed sigma of 10 m per axis plus a fixed assumed bias
vector of magnitude b -- a map, coordinate, propagation or
calibration offset that repeats identically at a place. The
radial error follows a Rice distribution; its CDF is integrated
deterministically (Simpson quadrature over one axis) and the
radius containing 95% is found by bisection. The RMS of the mean
of an assumed 100 independent fixes at the same place is
sqrt(b^2 + 2 sigma^2 / 100). No value states any real bias,
sigma or accuracy.

Premissas (assumidas, não medidas): o erro horizontal é gaussiano
com sigma assumido de 10 m por eixo mais um vetor de viés fixo
assumido de módulo b -- deslocamento de mapa, coordenada,
propagação ou calibração que se repete igual no lugar. O erro
radial segue distribuição de Rice; sua CDF é integrada
deterministicamente (quadratura de Simpson sobre um eixo) e o
raio que contém 95% é achado por bisseção. O RMS da média de 100
posições independentes assumidas no mesmo lugar é
sqrt(b^2 + 2 sigma^2 / 100). Nenhum valor afirma viés, sigma ou
precisão reais.

| Assumed bias / Viés assumido | Radial RMS / RMS radial | Bias share of MSE / Parcela do viés no EQM | True coverage of nominal 95% circle / Cobertura verdadeira do círculo nominal de 95% | Radius containing 95% / Raio que contém 95% | RMS of mean of 100 fixes / RMS da média de 100 posições |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 m | 14.14 m | 0.0% | 95.0% | 24.48 m | 1.41 m |
| 5 m | 15.00 m | 11.1% | 93.1% | 25.92 m | 5.20 m |
| 10 m | 17.32 m | 33.3% | 86.7% | 29.40 m | 10.10 m |
| 15 m | 20.62 m | 52.9% | 75.1% | 33.69 m | 15.07 m |
| 20 m | 24.49 m | 66.7% | 58.5% | 38.26 m | 20.05 m |
| 30 m | 33.17 m | 81.8% | 22.9% | 47.77 m | 30.03 m |

The nominal circle keeps its radius while its coverage collapses:
at an assumed bias of 20 m it covers about 58.5%, not 95%, and the
radius truly containing 95% is about 38.26 m. Averaging does not
rescue it -- the mean of an assumed 100 fixes converges to the
bias itself (about 20.05 m RMS at an assumed 20 m bias, against
about 1.41 m with no bias), so a long dwell produces a very
precise estimate of the wrong place.

O círculo nominal mantém o raio enquanto a cobertura desaba: a
viés assumido de 20 m cobre cerca de 58,5%, não 95%, e o raio que
contém 95% de fato é cerca de 38,26 m. Média não resgata -- a
média de 100 posições assumidas converge para o próprio viés
(cerca de 20,05 m de RMS a viés assumido de 20 m, contra cerca de
1,41 m sem viés), logo permanência longa produz estimativa muito
precisa do lugar errado.

Reading: dispersion around a biased centre is not accuracy.
Consequences for the plan: every pilot stratum publishes the mean
bias vector (magnitude and direction) separately from the
dispersion around it, a bias correction counts only when measured
against independent ground truth and remeasured by season, and no
accuracy claim may rest on averaging many fixes without declaring
the bias the average preserves.

Leitura: dispersão ao redor de centro enviesado não é precisão.
Consequências para o plano: cada estrato do piloto publica o
vetor de viés médio (módulo e direção) separado da dispersão ao
redor dele, correção de viés só vale medida contra verdade de
campo independente e remedida por estação do ano, e nenhuma
afirmação de precisão pode apoiar-se em média de muitas posições
sem declarar o viés que a média preserva.

## Between-device variance / Variância entre aparelhos

Assumptions (assumed, not measured): per-axis error splits into an
assumed within-device sigma of 10 m (fix-to-fix noise on one
handset) and an assumed between-device sigma of 8 m (each
handset's own persistent offset). A single fix on a randomly drawn
device has sigma sqrt(10^2 + 8^2) = about 12.81 m; the intraclass
correlation is 64/164 = about 0.39. The standard error of the
grand mean over D devices with n fixes each is
sqrt(64/D + 100/(D n)). No value states any real device or sigma.

Premissas (assumidas, não medidas): o erro por eixo se divide em
sigma assumido dentro do aparelho de 10 m (ruído posição a posição
num aparelho) e sigma assumido entre aparelhos de 8 m
(deslocamento persistente próprio de cada aparelho). Uma posição
num aparelho sorteado tem sigma sqrt(10^2 + 8^2) = cerca de
12,81 m; a correlação intraclasse é 64/164 = cerca de 0,39. O
erro-padrão da média geral sobre D aparelhos com n posições cada é
sqrt(64/D + 100/(D n)). Nenhum valor afirma aparelho ou sigma reais.

| Assumed allocation (devices x fixes) / Alocação assumida (aparelhos x posições) | Total fixes / Posições totais | Standard error of grand mean / Erro-padrão da média geral | Naive SE if independent / EP ingênuo se independentes | Design effect / Efeito de desenho | Effective independent fixes / Posições independentes efetivas |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 x 1000 | 1000 | 8.01 m | 0.41 m | 390.85 | 2.56 |
| 10 x 100 | 1000 | 2.55 m | 0.41 m | 39.63 | 25.23 |
| 50 x 20 | 1000 | 1.17 m | 0.41 m | 8.41 | 118.84 |
| 100 x 10 | 1000 | 0.86 m | 0.41 m | 4.51 | 221.62 |
| 1000 x 1 | 1000 | 0.41 m | 0.41 m | 1.00 | 1000.00 |

The fix count is identical in every row; only the allocation
changes, and the standard error moves by a factor of about 20.
Treating clustered fixes as independent understates the standard
error by about 6.3x at 10 x 100. A pilot that logs a million fixes
on a handful of handsets has measured those handsets very
precisely and the population barely at all.

A contagem de posições é idêntica em toda linha; só a alocação
muda, e o erro-padrão se move por fator de cerca de 20. Tratar
posições agrupadas como independentes subestima o erro-padrão em
cerca de 6,3x em 10 x 100. Piloto que registra um milhão de
posições em poucos aparelhos mediu esses aparelhos com muita
precisão e a população quase nada.

Reading: repetitions are not sample size. Consequences for the
plan: every pilot stratum declares distinct devices and device
classes, fixes per device, estimated within/between variance
components and effective sample size; pilot budget buys devices
and sites before repetitions, and no population claim may rest on
a raw fix count.

Leitura: repetição não é tamanho de amostra. Consequências para o
plano: cada estrato do piloto declara aparelhos distintos e
classes de aparelho, posições por aparelho, componentes de
variância dentro/entre estimados e tamanho efetivo de amostra;
orçamento de piloto compra aparelhos e sítios antes de repetições,
e nenhuma afirmação sobre a população pode apoiar-se em contagem
bruta de posições.

## Confidence vs prediction interval / Intervalo de confiança versus predição

Assumptions (assumed, not measured): per-axis errors are assumed
independent normal with assumed sigma of 10 m, and the assumed
95% multiplier is z = 1.959964. The confidence interval for the
mean error has half-width z*sigma/sqrt(n); the prediction
interval for the next single fix has half-width
z*sigma*sqrt(1 + 1/n), which never falls below about 19.60 m.
No value states any real sigma, accuracy or pilot.

Premissas (assumidas, não medidas): erros por eixo assumidos
normais independentes com sigma assumido de 10 m, e o
multiplicador assumido de 95% é z = 1,959964. O intervalo de
confiança para o erro médio tem semilargura z*sigma/sqrt(n); o
intervalo de predição para a próxima posição individual tem
semilargura z*sigma*sqrt(1 + 1/n), que nunca cai abaixo de
cerca de 19,60 m. Nenhum valor afirma sigma, precisão ou
piloto reais.

| Assumed sample size / Tamanho de amostra assumido | Confidence half-width, mean / Semilargura de confiança, média | Prediction half-width, next fix / Semilargura de predição, próxima posição | Ratio / Razão | Individual fixes inside confidence interval / Posições individuais dentro do intervalo de confiança |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 6.20 m | 20.56 m | 3.32 | 46.5% |
| 25 | 3.92 m | 19.99 m | 5.10 | 30.5% |
| 100 | 1.96 m | 19.70 m | 10.05 | 15.5% |
| 1000 | 0.62 m | 19.61 m | 31.64 | 4.9% |
| 10000 | 0.20 m | 19.60 m | 100.01 | 1.6% |

More pilot data locates the average ever more precisely while
the spread the next user experiences stays put: at an assumed
10,000 fixes the mean is known to about 0.20 m, yet the next
fix still needs about 19.60 m. Quoting the confidence
half-width as if it bounded an individual position covers only
about 15.5% of fixes at an assumed n = 100 and about 1.6% at
an assumed n = 10,000 -- the bigger the pilot, the more
misleading that quotation becomes.

Mais dados de piloto localizam a média cada vez melhor
enquanto a dispersão que o próximo usuário vive não se move:
com 10.000 posições assumidas a média é conhecida a cerca de
0,20 m, mas a próxima posição ainda pede cerca de 19,60 m.
Citar a semilargura de confiança como se limitasse uma
posição individual cobre só cerca de 15,5% das posições com
n assumido de 100 e cerca de 1,6% com n assumido de 10.000 —
quanto maior o piloto, mais enganosa fica essa citação.

Reading: precision of the estimate is not precision of the
service. Consequences for the plan: every published interval
declares whether it is a confidence interval for a mean or
percentile estimate, or a prediction/tolerance interval for
the next user, with n and sigma beside it; user-facing
accuracy claims use prediction or percentile intervals, never
the standard error of a pilot mean.

Leitura: precisão da estimativa não é precisão do serviço.
Consequências para o plano: todo intervalo publicado declara
se é intervalo de confiança para média ou estimativa de
percentil, ou intervalo de predição/tolerância para o próximo
usuário, com n e sigma ao lado; afirmações de precisão para o
usuário usam intervalos de predição ou percentis, nunca o
erro-padrão da média de um piloto.

## Equivalence testing / Teste de equivalência

Assumptions (assumed, not measured): two layers are compared on
per-axis mean error, each fix assumed independent normal with
assumed sigma of 10 m, n assumed fixes per layer, so the
difference of means has standard error sqrt(2)*sigma/sqrt(n).
Equivalence within an assumed margin of 5 m is declared only
when the assumed 90% confidence interval for the difference
lies wholly inside +/-5 m (two one-sided tests). No value
states any real sigma, margin, layer or pilot.

Premissas (assumidas, não medidas): duas camadas são comparadas
no erro médio por eixo, cada posição assumida normal
independente com sigma assumido de 10 m, n posições assumidas
por camada, logo a diferença de médias tem erro-padrão
sqrt(2)*sigma/sqrt(n). Equivalência dentro de margem assumida
de 5 m só é declarada quando o intervalo de confiança assumido
de 90% para a diferença cabe inteiro em +/-5 m (dois testes
unilaterais). Nenhum valor afirma sigma, margem, camada ou
piloto reais.

| Assumed fixes per layer / Posições assumidas por camada | 90% interval half-width / Semilargura do intervalo de 90% | Power to declare equivalence at true zero / Poder de declarar equivalência com diferença verdadeira zero | Non-significant when true difference equals the margin / Não significativo quando a diferença verdadeira iguala a margem |
| ---: | ---: | ---: | ---: |
| 10 | 7.36 m | 0.0% | 79.9% |
| 25 | 4.65 m | 9.8% | 57.6% |
| 50 | 3.29 m | 60.8% | 29.5% |
| 100 | 2.33 m | 94.1% | 5.8% |
| 400 | 1.16 m | ~100% | ~0% |

At an assumed 10 fixes per layer the interval half-width of
about 7.36 m exceeds the assumed 5 m margin, so equivalence is
arithmetically impossible even if the observed difference is
exactly zero -- yet if the true difference equals the whole
margin, the ordinary significance test still reports "no
significant difference" about 79.9% of the time. At an assumed
25 per layer, equivalence power at true zero is only about
9.8% while non-significance at the margin is about 57.6%.
Equivalence first becomes possible at an assumed 22 fixes per
layer and needs an assumed 69 per layer for 80% power at true
zero; tightening the assumed margin to 2 m would need about
429 per layer. A small pilot therefore manufactures "no
significant difference" precisely when it can prove nothing.

Com 10 posições assumidas por camada a semilargura do
intervalo, cerca de 7,36 m, passa da margem assumida de 5 m,
logo equivalência é aritmeticamente impossível mesmo com
diferença observada exatamente zero — mas se a diferença
verdadeira iguala a margem inteira, o teste de significância
comum ainda reporta "sem diferença significativa" cerca de
79,9% das vezes. Com 25 assumidas por camada, o poder de
declarar equivalência com diferença verdadeira zero é só cerca
de 9,8%, enquanto a não significância na margem é cerca de
57,6%. Equivalência só se torna possível com 22 posições
assumidas por camada e pede 69 assumidas por camada para 80%
de poder com diferença verdadeira zero; apertar a margem
assumida para 2 m pediria cerca de 429 por camada. Piloto
pequeno, portanto, fabrica "sem diferença significativa"
exatamente quando não prova nada.

Reading: absence of significance certifies nothing.
Consequences for the plan: every claim that a terrestrial
layer matches, replaces or is no worse than another declares
a pre-registered equivalence or non-inferiority margin, the
confidence interval for the difference against that margin,
and the power at true zero; "no significant difference" is
banned as evidence of sameness in pilot reports.

Leitura: ausência de significância não certifica nada.
Consequências para o plano: toda afirmação de que uma camada
terrestre iguala, substitui ou não é pior que outra declara
margem pré-registrada de equivalência ou não inferioridade, o
intervalo de confiança da diferença contra essa margem e o
poder com diferença verdadeira zero; "sem diferença
significativa" é proibido como evidência de igualdade em
relatórios de piloto.

## Fleet maximum error / Erro máximo da frota

Assumptions (assumed, not measured): radial errors are assumed
independent Rayleigh with assumed per-axis sigma of 10 m, so one
fix exceeds an assumed limit of 50 m with probability
exp(-50^2/(2*10^2)), about 3.73e-6; N assumed fixes expect N
times that many exceedances, at least one occurs with
probability 1-(1-p)^N, and the median of the maximum of N fixes
is sigma*sqrt(-2*ln(1-0.5^(1/N))). No value states any real
sigma, limit, layer or user count.

Premissas (assumidas, não medidas): erros radiais assumidos
Rayleigh independentes com sigma assumido por eixo de 10 m,
logo uma posição passa de limite assumido de 50 m com
probabilidade exp(-50^2/(2*10^2)), cerca de 3,73e-6; N posições
assumidas esperam N vezes esse número de excedências, pelo
menos uma ocorre com probabilidade 1-(1-p)^N, e a mediana do
máximo de N posições é sigma*sqrt(-2*ln(1-0,5^(1/N))). Nenhum
valor afirma sigma, limite, camada ou número de usuários reais.

| Assumed fixes / Posições assumidas | Median of maximum radial error / Mediana do erro radial máximo | Expected fixes beyond assumed 50 m / Posições esperadas além dos 50 m assumidos | Probability of at least one beyond / Probabilidade de pelo menos uma além |
| ---: | ---: | ---: | ---: |
| 100 | 31.54 m | 0.0004 | 0.04% |
| 1,000 | 38.14 m | 0.0037 | 0.37% |
| 10,000 | 43.77 m | 0.0373 | 3.66% |
| 100,000 | 48.74 m | 0.3727 | 31.1% |
| 1,000,000 | 53.26 m | 3.7267 | 97.6% |
| 10,000,000 | 57.42 m | 37.2665 | ~100% |

Per fix, the assumed sigma gives P80 of about 17.94 m and even
P99.9 of about 37.17 m, comfortably inside the assumed 50 m
limit -- yet the median worst fix of an assumed 1,000,000 fixes
is about 53.26 m, about 3.73 exceedances are expected, and at
least one fix beyond the limit occurs about 97.6% of the time.
Holding the median maximum at the assumed limit over an assumed
1,000,000 fixes needs sigma of about 9.39 m, and a 1% chance of
any exceedance needs about 8.24 m. Correlated or common-mode
errors break the independence premise and can make exceedances
arrive together; they do not rescue a per-fix percentile claim.

Por posição, o sigma assumido dá P80 de cerca de 17,94 m e até
P99,9 de cerca de 37,17 m, folgados dentro do limite assumido
de 50 m — mas a mediana da pior posição entre 1.000.000 de
posições assumidas é cerca de 53,26 m, esperam-se cerca de 3,73
excedências e pelo menos uma posição além do limite ocorre
cerca de 97,6% das vezes. Manter a mediana do máximo no limite
assumido em 1.000.000 de posições assumidas pede sigma de cerca
de 9,39 m, e chance de 1% de alguma excedência pede cerca de
8,24 m. Erros correlacionados ou de modo comum quebram a
premissa de independência e podem fazer excedências chegarem
juntas; não salvam afirmação de percentil por posição.

Reading: the fleet draws from the tail every day.
Consequences for the plan: every accuracy target declares
whether it binds per fix, per user-day or per fleet-day, with
the assumed fix count beside any worst-case or exceedance
claim; operations monitor the observed daily maximum and
exceedance count against the limit, not only percentiles, and
a percentile met in a pilot is never quoted as a bound on the
worst user at national scale.

Leitura: a frota sorteia da cauda todo dia.
Consequências para o plano: toda meta de precisão declara se
vincula por posição, por usuário-dia ou por frota-dia, com o
número assumido de posições ao lado de qualquer afirmação de
pior caso ou excedência; a operação monitora o máximo diário
observado e a contagem de excedências contra o limite, não só
percentis, e percentil cumprido em piloto nunca é citado como
limite do pior usuário em escala nacional.

## Coverage weighting / Ponderação da cobertura

Assumptions (assumed, not measured): exact two-zone arithmetic.
An assumed dense zone holds 10% of the area and 80% of the
population and is 99% covered; the assumed sparse zone holds
the remaining 90% of area and 20% of population at the assumed
covered fraction in each row. Population-weighted coverage
weights the two fractions 80/20, area-weighted coverage weights
them 10/90. No value states any real area, population share,
coverage or target.

Premissas (assumidas, não medidas): aritmética exata de duas
zonas. Zona densa assumida detém 10% da área e 80% da
população e está 99% coberta; a zona esparsa assumida detém os
90% restantes da área e 20% da população, na fração coberta
assumida de cada linha. Cobertura ponderada por população pesa
as duas frações 80/20; ponderada por área, 10/90. Nenhum valor
afirma área, parcela populacional, cobertura ou meta reais.

| Assumed sparse-zone coverage / Cobertura assumida da zona esparsa | Population-weighted coverage / Cobertura ponderada por população | Area-weighted coverage / Cobertura ponderada por área | Gap / Diferença | Uncovered per million assumed people / Descobertos por milhão de pessoas assumidas |
| ---: | ---: | ---: | ---: | ---: |
| 0% | 79.2% | 9.9% | 69.3 points / pontos | 208,000 |
| 25% | 84.2% | 32.4% | 51.8 points / pontos | 158,000 |
| 50% | 89.2% | 54.9% | 34.3 points / pontos | 108,000 |
| 75% | 94.2% | 77.4% | 16.8 points / pontos | 58,000 |
| 90% | 97.2% | 90.9% | 6.3 points / pontos | 28,000 |
| 100% | 99.2% | 99.9% | -0.7 points / pontos | 8,000 |

The same transmitters support both headlines: with the assumed
sparse zone half covered, coverage is 89.2% by population and
54.9% by area. Inverting the arithmetic, an assumed 95% target
demands 79.0% sparse-zone coverage read by population but about
94.6% read by area -- two different programmes behind one
number. The gap only closes when the sparse zone is nearly
fully covered, and even then the assumed 1% dense shortfall
leaves 8,000 uncovered per million assumed people.

Os mesmos transmissores sustentam as duas manchetes: com a zona
esparsa assumida metade coberta, a cobertura é 89,2% por
população e 54,9% por área. Invertendo a aritmética, meta
assumida de 95% pede 79,0% de cobertura da zona esparsa lida
por população mas cerca de 94,6% lida por área — dois programas
diferentes atrás de um número. A diferença só fecha quando a
zona esparsa está quase toda coberta, e mesmo então a falha
densa assumida de 1% deixa 8.000 descobertos por milhão de
pessoas assumidas.

Reading: one percentage hides two countries.
Consequences for the plan: every coverage claim declares both
weightings, the zone definitions and shares behind them,
uncovered people and uncovered area beside any percentage, and
the worst-served zone by name; phase targets state which
weighting they bind, because a population target can be met
while most of the territory -- roads, farms, rivers, borders
and low-resident disaster areas -- remains uncovered.

Leitura: uma porcentagem esconde dois países.
Consequências para o plano: toda afirmação de cobertura declara
as duas ponderações, as definições e parcelas das zonas por
trás delas, pessoas descobertas e área descoberta ao lado de
qualquer porcentagem, e a zona pior servida pelo nome; metas de
fase declaram qual ponderação vinculam, porque meta por
população pode ser cumprida com a maior parte do território —
estradas, fazendas, rios, fronteiras e áreas de desastre com
poucos moradores — ainda descoberta.

## Coverage diminishing returns / Retornos decrescentes da cobertura

Exact arithmetic under stated premises, not a claim about any
real network: each assumed site covers an assumed fraction f of
the territory, sited without coordination with coverage already
present, so each site removes fraction f of the still-uncovered
remainder and coverage after n sites is 1 - (1 - f)**n. No value
states any real footprint, site count, coverage or cost.

Aritmética exata sob premissas declaradas, não afirmação sobre
rede real alguma: cada sítio assumido cobre fração assumida f do
território, locado sem coordenação com a cobertura já presente,
de modo que cada sítio remove a fração f apenas do restante
descoberto e a cobertura após n sítios é 1 - (1 - f)**n. Nenhum
valor afirma pegada, contagem de sítios, cobertura ou custo reais.

| Assumed site footprint / Pegada assumida do sítio | Assumed sites to 50% / Sítios assumidos até 50% | To 90% / Até 90% | To 99% / Até 99% | To 99.9% / Até 99,9% | Marginal sites per point at 99% / Sítios marginais por ponto a 99% |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5% | 13.51 / 13,51 | 44.89 / 44,89 | 89.78 / 89,78 | 134.67 / 134,67 | 19.50 / 19,50 |
| 10% | 6.58 / 6,58 | 21.85 / 21,85 | 43.71 / 43,71 | 65.56 / 65,56 | 9.49 / 9,49 |
| 20% | 3.11 / 3,11 | 10.32 / 10,32 | 20.64 / 20,64 | 30.96 / 30,96 | 4.48 / 4,48 |

Site count is logarithmic in the uncovered remainder: halving
what is uncovered always costs the same number of sites, so at
any assumed footprint going from 90% to 99% covered costs exactly
as many sites as going from nothing to 90%. Marginal assumed
sites per extra percentage point grow as 1 / (1 - coverage): at
an assumed 10% footprint, about 0.19 at 50% coverage, about 0.95
at 90% and about 9.49 at 99%, where 99% of each new site's
footprint overlaps coverage already present.

A contagem de sítios é logarítmica no restante descoberto:
reduzir o descoberto à metade custa sempre o mesmo número de
sítios, de modo que, a qualquer pegada assumida, ir de 90% a 99%
de cobertura custa exatamente tantos sítios quanto ir de nada a
90%. Os sítios assumidos marginais por ponto percentual extra
crescem como 1 / (1 - cobertura): com pegada assumida de 10%,
cerca de 0,19 a 50% de cobertura, cerca de 0,95 a 90% e cerca de
9,49 a 99%, onde 99% da pegada de cada sítio novo se sobrepõe à
cobertura já presente.

Reading: coverage cost is a curve, not a unit price.
Consequences for the plan: every phase target declares sites and
cost per additional percentage point at the target range, the
siting rule that targets the uncovered remainder (planned siting
beats this uncoordinated bound), and the crossover where a
complementary layer -- accessory, offline map, civil radio or
eLoran -- becomes cheaper than chasing the last point with the
same layer; a linear budget per coverage point underfunds the
end of the curve.

Leitura: custo de cobertura é curva, não preço unitário.
Consequências para o plano: toda meta de fase declara sítios e
custo por ponto percentual adicional na faixa da meta, a regra de
locação que mira o restante descoberto (locação planejada vence
esse limite sem coordenação) e o ponto de cruzamento em que
camada complementar — acessório, mapa offline, rádio civil ou
eLoran — fica mais barata que perseguir o último ponto com a
mesma camada; orçamento linear por ponto de cobertura
subfinancia o fim da curva.

## Signal coverage versus fix coverage / Cobertura de sinal versus cobertura de posição

Exact Poisson arithmetic under stated premises, not a claim
about any real network: the count of transmitters in range at a
point is assumed Poisson with assumed mean lambda, so the chance
of at least k in range is the Poisson upper tail. One signal in
range is communication coverage; a position fix needs several
transmitters at once. No value states any real density,
coverage or minimum-count requirement.

Aritmética de Poisson exata sob premissas declaradas, não
afirmação sobre rede real alguma: a contagem de transmissores ao
alcance num ponto é assumida Poisson com média assumida lambda,
de modo que a chance de pelo menos k ao alcance é a cauda
superior de Poisson. Um sinal ao alcance é cobertura de
comunicação; uma posição precisa de vários transmissores ao
mesmo tempo. Nenhum valor afirma densidade, cobertura ou
exigência de contagem mínima reais.

| Assumed mean in range / Média assumida ao alcance | At least 1 / Pelo menos 1 | At least 3 / Pelo menos 3 | At least 4 / Pelo menos 4 | At least 5 / Pelo menos 5 |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 86.5% / 86,5% | 32.3% / 32,3% | 14.3% / 14,3% | 5.3% / 5,3% |
| 3 | 95.0% / 95,0% | 57.7% / 57,7% | 35.3% / 35,3% | 18.5% / 18,5% |
| 5 | 99.3% / 99,3% | 87.5% / 87,5% | 73.5% / 73,5% | 56.0% / 56,0% |
| 8 | 100.0% / 100,0% | 98.6% / 98,6% | 95.8% / 95,8% | 90.0% / 90,0% |

The same transmitters read as two different networks: an
assumed mean of 3 in range puts at least one signal in about
95.0% of places but at least four in only about 35.3%, and an
assumed mean of 5 reads about 99.3% for one signal against
about 73.5% for four. An assumed 95% chance needs an assumed
mean of about 3.00 for one transmitter, about 6.30 for three,
about 7.75 for four and about 9.15 for five -- about 2.59 times
the density for four as for one, at the same headline
percentage. Planned siting and measured geometry move a real
network off this random-placement bound in either direction,
which is why the bound is a warning about definitions, not a
design.

Os mesmos transmissores leem como duas redes diferentes: média
assumida de 3 ao alcance põe pelo menos um sinal em cerca de
95,0% dos lugares, mas pelo menos quatro em apenas cerca de
35,3%, e média assumida de 5 lê cerca de 99,3% para um sinal
contra cerca de 73,5% para quatro. Chance assumida de 95% pede
média assumida de cerca de 3,00 para um transmissor, cerca de
6,30 para três, cerca de 7,75 para quatro e cerca de 9,15 para
cinco — cerca de 2,59 vezes a densidade para quatro em relação
a um, na mesma porcentagem de manchete. Locação planejada e
geometria medida afastam uma rede real desse limite de locação
aleatória em qualquer direção, e é por isso que o limite é
aviso sobre definições, não projeto.

Reading: coverage without a count is a communication claim.
Consequences for the plan: every coverage claim declares the
minimum transmitter count it means, the assumed or measured
density and geometry behind it, and fix availability separately
from signal availability; a map coloured by one signal in range
must never be presented as a map of where a position can be
obtained, and phase targets bind the count the service actually
needs, with one spare above the minimum where integrity
checking is promised.

Leitura: cobertura sem contagem é afirmação de comunicação.
Consequências para o plano: toda afirmação de cobertura declara
a contagem mínima de transmissores que ela significa, a
densidade e a geometria assumidas ou medidas por trás dela, e a
disponibilidade de posição separada da disponibilidade de
sinal; mapa colorido por um sinal ao alcance nunca pode ser
apresentado como mapa de onde uma posição pode ser obtida, e
metas de fase vinculam a contagem de que o serviço realmente
precisa, com um transmissor de sobra acima do mínimo onde
checagem de integridade é prometida.

## Series-chain availability / Disponibilidade da cadeia em série

Exact arithmetic under stated premises, not a claim about any
real service: a delivered position needs every link in series
at once -- transmitters up, time synchronisation, assistance
or backhaul, site power, receiver software -- so under an
assumed independence premise the end-to-end availability is
the product of the per-link availabilities. No value states
any real link, chain or requirement.

Aritmética exata sob premissas declaradas, não afirmação sobre
serviço real algum: posição entregue precisa de todos os elos
em série ao mesmo tempo — transmissores no ar, sincronização
de tempo, assistência ou enlace de retorno, energia do sítio,
programa do receptor —, logo sob premissa assumida de
independência a disponibilidade de ponta a ponta é o produto
das disponibilidades por elo. Nenhum valor afirma elo, cadeia
ou exigência reais.

| Assumed per link / Assumido por elo | 1 link / 1 elo | 3 links / 3 elos | 5 links / 5 elos | 8 links / 8 elos | 10 links / 10 elos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 99% | 99.00% / 99,00% | 97.03% / 97,03% | 95.10% / 95,10% | 92.27% / 92,27% | 90.44% / 90,44% |
| 99.9% / 99,9% | 99.90% / 99,90% | 99.70% / 99,70% | 99.50% / 99,50% | 99.20% / 99,20% | 99.00% / 99,00% |
| 99.99% / 99,99% | 99.99% / 99,99% | 99.97% / 99,97% | 99.95% / 99,95% | 99.92% / 99,92% | 99.90% / 99,90% |

Five assumed links at an assumed 99.9% each deliver about
99.50% end to end -- about 43.7 hours a year down, five times
the single-link figure -- and five at an assumed 99% deliver
about 95.10%, about 429.3 hours a year. An assumed 99.9%
end-to-end target over five equal links forces each link to
about 99.980%, a downtime budget of about 1.75 hours per link
per year (over ten equal links, about 99.990% and about
0.88 hours). One assumed 99% weak link caps four assumed
99.99% links at about 98.96% (about 91.1 hours a year):
perfecting the strong links gains at most about 3.5 hours a
year, while duplicating the weak link in parallel lifts the
chain to about 99.95% (about 4.4 hours a year). Correlated
failures make the product optimistic, so it is a ceiling, not
a promise.

Cinco elos assumidos a 99,9% assumidos cada entregam cerca de
99,50% de ponta a ponta — cerca de 43,7 horas por ano fora,
cinco vezes o valor de um elo só — e cinco a 99% assumidos
entregam cerca de 95,10%, cerca de 429,3 horas por ano. Meta
assumida de 99,9% de ponta a ponta sobre cinco elos iguais
força cada elo a cerca de 99,980%, orçamento de
indisponibilidade de cerca de 1,75 hora por elo por ano
(sobre dez elos iguais, cerca de 99,990% e cerca de
0,88 hora). Um elo fraco assumido de 99% limita quatro elos
assumidos de 99,99% a cerca de 98,96% (cerca de 91,1 horas
por ano): aperfeiçoar os elos fortes ganha no máximo cerca
de 3,5 horas por ano, enquanto duplicar o elo fraco em
paralelo eleva a cadeia a cerca de 99,95% (cerca de
4,4 horas por ano). Falhas correlacionadas tornam o produto
otimista, logo ele é teto, não promessa.

Reading: availability is a chain, and the weakest link is the
service. Consequences for the plan: every availability claim
inventories the series chain link by link, declares the
per-link downtime budget against the end-to-end target,
duplicates or removes the weakest link before polishing the
strong ones, and reports measured end-to-end availability
separately from any single link's figure.

Leitura: disponibilidade é cadeia, e o elo mais fraco é o
serviço. Consequências para o plano: toda afirmação de
disponibilidade inventaria a cadeia em série elo a elo,
declara o orçamento de indisponibilidade por elo contra a
meta de ponta a ponta, duplica ou elimina o elo mais fraco
antes de polir os fortes e reporta a disponibilidade de
ponta a ponta medida separada do valor de qualquer elo só.

## Common-cause redundancy / Redundância com causa comum

Exact arithmetic under stated premises, not a claim about any
real service: duplicating a link only squares its
unavailability if the copies fail independently. Under an
assumed common-cause fraction beta of each link's failures --
shared site power, shared backhaul, shared software, shared
flood or interference -- the beta-factor model gives system
unavailability beta*q + (1-beta)*q**n for n assumed copies each
with assumed unavailability q. No value states any real link,
fraction or requirement.

Aritmética exata sob premissas declaradas, não afirmação sobre
serviço real algum: duplicar um elo só eleva sua
indisponibilidade ao quadrado se as cópias falharem de forma
independente. Sob fração assumida beta de causa comum nas
falhas de cada elo — energia do sítio compartilhada, enlace de
retorno compartilhado, programa compartilhado, enchente ou
interferência compartilhadas —, o modelo de fator beta dá
indisponibilidade do sistema beta*q + (1-beta)*q**n para n
cópias assumidas, cada uma com indisponibilidade assumida q.
Nenhum valor afirma elo, fração ou exigência reais.

| Assumed beta / Beta assumido | 2 copies of assumed 99% / 2 cópias de 99% assumidos | 3 copies / 3 cópias | 2 copies of assumed 99.9% / 2 cópias de 99,9% assumidos |
| ---: | ---: | ---: | ---: |
| 0 | 99.99% / 99,99% | 99.9999% / 99,9999% | 99.9999% / 99,9999% |
| 0.01 / 0,01 | 99.9801% / 99,9801% | 99.9899% / 99,9899% | 99.9989% / 99,9989% |
| 0.05 / 0,05 | 99.9405% / 99,9405% | 99.9499% / 99,9499% | 99.9949% / 99,9949% |
| 0.10 / 0,10 | 99.891% / 99,891% | 99.8999% / 99,8999% | 99.9899% / 99,9899% |
| 0.25 / 0,25 | 99.7425% / 99,7425% | 99.7499% / 99,7499% | 99.9749% / 99,9749% |
| 0.50 / 0,50 | 99.495% / 99,495% | 99.50% / 99,50% | 99.9499% / 99,9499% |

Two assumed 99% links read 99.99% (about 0.876 hours a year
down) only at assumed beta zero. At an assumed beta of 0.10
they read about 99.891%, about 9.548 hours a year, and a third
identical copy gains only about 0.780 hours a year, because
the common-cause floor beta*q, not the copy count, is the
service. At an assumed beta of 0.50 the pair is back near one
link, about 99.495% and about 44.238 hours a year. Meeting an
assumed 99.9% target with two assumed 99% links requires beta
at or below about 0.0909, and an assumed 99.99% target is
unreachable at any beta above zero; with two assumed 99.9%
links, an assumed 99.99% target requires beta at or below
about 0.0991. Cutting beta from an assumed 0.10 to an assumed
0.01 gains about 7.805 hours a year, roughly ten times the
third copy.

Dois elos assumidos de 99% leem 99,99% (cerca de 0,876 hora
por ano fora) só com beta assumido zero. Com beta assumido de
0,10 leem cerca de 99,891%, cerca de 9,548 horas por ano, e
uma terceira cópia idêntica ganha só cerca de 0,780 hora por
ano, porque o piso de causa comum beta*q, não o número de
cópias, é o serviço. Com beta assumido de 0,50 o par volta a
quase um elo só, cerca de 99,495% e cerca de 44,238 horas por
ano. Atingir meta assumida de 99,9% com dois elos assumidos de
99% exige beta até cerca de 0,0909, e meta assumida de 99,99%
é inalcançável com qualquer beta acima de zero; com dois elos
assumidos de 99,9%, meta assumida de 99,99% exige beta até
cerca de 0,0991. Cortar beta de 0,10 assumido para 0,01
assumido ganha cerca de 7,805 horas por ano, cerca de dez
vezes a terceira cópia.

Reading: redundancy without diversity is one failure wearing
two nameplates. Consequences for the plan: every redundancy
claim declares the assumed or measured common-cause fraction
and what is actually shared -- site, power, backhaul,
software, spectrum, flood plain -- buys diversity that lowers
beta before another identical copy, and tests the pair by
failing the shared parts, not only one copy at a time.

Leitura: redundância sem diversidade é uma falha só com duas
placas. Consequências para o plano: toda afirmação de
redundância declara a fração de causa comum assumida ou
medida e o que de fato é compartilhado — sítio, energia,
enlace de retorno, programa, espectro, várzea de enchente —,
compra diversidade que reduz beta antes de outra cópia
idêntica e testa o par derrubando as partes compartilhadas,
não só uma cópia por vez.

## Failover gap and untested standby / Lacuna de comutação e reserva não testada

Exact arithmetic under stated premises, not a claim about any
real service. Two gaps hide inside every parallel-redundancy
figure. First, switchover takes time: with an assumed primary
MTBF the expected failures a year are 8760/MTBF, and each one
costs the assumed detection-plus-switchover gap even when the
standby works perfectly. Second, a standby that only runs on
demand can fail silently between proof tests: under an assumed
dormant failure rate lambda and proof-test interval T, the
average probability it is already dead when demanded is exactly
1 - (1-exp(-lambda*T))/(lambda*T), about lambda*T/2. No value
states any real MTBF, gap, interval or requirement.

Aritmética exata sob premissas declaradas, não afirmação sobre
serviço real algum. Duas lacunas se escondem dentro de todo
número de redundância em paralelo. Primeira: comutar leva
tempo — com MTBF primário assumido, as falhas esperadas por
ano são 8760/MTBF, e cada uma custa a lacuna assumida de
detecção mais comutação mesmo com a reserva funcionando
perfeitamente. Segunda: reserva que só roda sob demanda pode
falhar em silêncio entre testes de prova — sob taxa dormente
assumida lambda e intervalo de teste T, a probabilidade média
de ela já estar morta quando demandada é exatamente
1 - (1-exp(-lambda*T))/(lambda*T), cerca de lambda*T/2.
Nenhum valor afirma MTBF, lacuna, intervalo ou exigência reais.

| Assumed primary MTBF / MTBF primário assumido | Failures/year / Falhas/ano | Gap 60 s / Lacuna de 60 s | Gap 600 s / Lacuna de 600 s | Gap 3600 s / Lacuna de 3600 s |
| ---: | ---: | ---: | ---: | ---: |
| 100 h | 87.6 / 87,6 | 1.46 h/year / 1,46 h/ano | 14.6 h/year / 14,6 h/ano | 87.6 h/year / 87,6 h/ano |
| 1,000 h / 1.000 h | 8.76 / 8,76 | 0.146 h/year / 0,146 h/ano | 1.46 h/year / 1,46 h/ano | 8.76 h/year / 8,76 h/ano |
| 10,000 h / 10.000 h | 0.876 / 0,876 | 0.0146 h/year / 0,0146 h/ano | 0.146 h/year / 0,146 h/ano | 0.876 h/year / 0,876 h/ano |

| Assumed dormant MTBF / MTBF dormente assumido | Proof test 24 h / Teste a 24 h | 168 h | 720 h | 8,760 h / 8.760 h |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 h / 1.000 h | 1.19% / 1,19% | 7.95% / 7,95% | 28.72% / 28,72% | 88.59% / 88,59% |
| 10,000 h / 10.000 h | 0.12% / 0,12% | 0.84% / 0,84% | 3.52% / 3,52% | 33.38% / 33,38% |

An assumed 1,000 h primary MTBF fails about 8.76 times a year,
so an assumed one-hour switchover gap spends about 8.76 hours
a year -- the whole budget of an assumed 99.9% target -- before
any repair, common cause or standby failure is counted, and the
gap alone fits an assumed 99.99% target only up to an assumed
360 seconds at that MTBF (an assumed 100 h MTBF allows only an
assumed 360 seconds even for 99.9%). The standby side is worse
when untested: at an assumed dormant MTBF of 10,000 h,
proof-tested yearly it is already dead on demand about 33.4% of
the time -- roughly three of the assumed 8.76 yearly demands --
monthly about 3.5% and weekly about 0.84%.

MTBF primário assumido de 1.000 h falha cerca de 8,76 vezes
por ano, logo lacuna de comutação assumida de uma hora gasta
cerca de 8,76 horas por ano — todo o orçamento de uma meta
assumida de 99,9% — antes de contar reparo, causa comum ou
falha da reserva, e a lacuna sozinha cabe numa meta assumida
de 99,99% só até 360 segundos assumidos nesse MTBF (MTBF
assumido de 100 h permite só 360 segundos assumidos mesmo
para 99,9%). O lado da reserva é pior sem teste: com MTBF
dormente assumido de 10.000 h, testada uma vez por ano ela já
está morta na demanda cerca de 33,4% das vezes — cerca de três
das 8,76 demandas anuais assumidas —, mensalmente cerca de
3,5% e semanalmente cerca de 0,84%.

Reading: redundancy has a clock and an expiry date.
Consequences for the plan: every redundancy claim declares the
measured end-to-end switchover gap with detection included, the
standby proof-test interval and the resulting probability of
being dead on demand, and exercises real failover on a calendar
under load; availability computed with instant switchover and an
immortal standby is a headline, not a service.

Leitura: redundância tem relógio e prazo de validade.
Consequências para o plano: toda afirmação de redundância
declara a lacuna de comutação medida de ponta a ponta, com
detecção incluída, o intervalo de teste de prova da reserva e
a probabilidade resultante de ela estar morta na demanda, e
exercita a comutação real em calendário sob carga;
disponibilidade calculada com comutação instantânea e reserva
imortal é manchete, não serviço.

## Spare stockout and lead time / Falta de sobressalente e prazo de reposição

Exact Poisson arithmetic under stated premises, not a claim
about any real fleet, part or supplier. Failures needing a
part arrive at an assumed fleet rate; during an assumed
replenishment lead time the expected demand is
mu = rate x lead_days / 365, and with s spares on the shelf
a stockout -- a failure with no part to fit -- has exact
probability P(N > s) for N Poisson(mu). No value states any
real failure rate, lead time, stock level or requirement.

Aritmética exata de Poisson sob premissas declaradas, não
afirmação sobre frota, peça ou fornecedor reais. Falhas que
pedem peça chegam a uma taxa assumida da frota; durante um
prazo assumido de reposição a demanda esperada é
mu = taxa x prazo_dias / 365 e, com s sobressalentes na
prateleira, a falta de peça -- falha sem peça para instalar
-- tem probabilidade exata P(N > s) para N de Poisson(mu).
Nenhum valor afirma taxa de falha, prazo, estoque ou
exigência reais.

| Assumed failures/year, lead / Falhas/ano, prazo assumidos | mu | Stockout, 1 spare / Falta, 1 sobressalente | 3 spares / 3 sobressalentes | 5 spares / 5 sobressalentes | Spares for 1% / Sobressalentes p/ 1% |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2/year, 7 d / 2/ano, 7 d | 0.04 / 0,04 | 0.07% / 0,07% | ~0% / ~0% | ~0% / ~0% | 1 |
| 2/year, 90 d / 2/ano, 90 d | 0.49 / 0,49 | 8.81% / 8,81% | 0.17% / 0,17% | ~0% / ~0% | 3 |
| 10/year, 30 d / 10/ano, 30 d | 0.82 / 0,82 | 19.91% / 19,91% | 1.00% / 1,00% | 0.02% / 0,02% | 3 |
| 10/year, 90 d / 10/ano, 90 d | 2.47 / 2,47 | 70.56% / 70,56% | 23.51% / 23,51% | 3.98% / 3,98% | 7 |
| 50/year, 30 d / 50/ano, 30 d | 4.11 / 4,11 | 91.61% / 91,61% | 58.76% / 58,76% | 23.22% / 23,22% | 9 |
| 50/year, 90 d / 50/ano, 90 d | 12.33 / 12,33 | ~100% / ~100% | 99.82% / 99,82% | 98.35% / 98,35% | 21 |

At an assumed 10 failures a year and an assumed 90-day lead
time, even 3 assumed spares still stock out in about 23.5%
of replenishment cycles and 7 are needed for an assumed 1%
target; at an assumed 50 a year and 90 days, 5 spares stock
out in about 98.3% of cycles and 21 are needed for 1%.
Halving the lead time roughly halves mu, so lead time and
shelf stock are substitutes that must be priced together;
a short assumed lead time rescues a thin shelf (assumed
2 a year, 7 days, 1 spare: well under 1%).

Com 10 falhas/ano assumidas e prazo assumido de 90 dias,
mesmo 3 sobressalentes assumidos ainda faltam em cerca de
23,5% dos ciclos de reposição e são necessários 7 para
meta assumida de 1%; com 50/ano assumidas e 90 dias, 5
sobressalentes faltam em cerca de 98,3% dos ciclos e são
necessários 21 para 1%. Cortar o prazo pela metade corta
mu aproximadamente pela metade, logo prazo e estoque são
substitutos precificados juntos; prazo assumido curto salva
prateleira fina (2/ano assumidas, 7 dias, 1 sobressalente:
bem menos de 1%).

Reading: repair time is capped by the shelf. Consequences
for the plan: every repair-time/availability claim declares,
per critical part, fleet demand rate, replenishment lead
time (including import and customs where applicable), shelf
stock per region and the resulting stockout probability;
MTTR computed assuming a part is always available is a
headline, not a service.

Leitura: o tempo de reparo é limitado pela prateleira.
Consequências para o plano: toda afirmação de tempo de
reparo/disponibilidade declara, por peça crítica, taxa de
demanda da frota, prazo de reposição (incluindo importação
e alfândega quando aplicável), estoque na prateleira por
região e probabilidade de falta resultante; MTTR calculado
supondo peça sempre disponível é manchete, não serviço.

## Repair crew queue / Fila de equipes de reparo

Exact M/M/c (Erlang C) arithmetic under stated premises,
not a claim about any real fleet, crew or region. Failures
needing a crew arrive as an assumed Poisson stream at rate
lambda per day; each of c assumed crews repairs in an
assumed mean of d days (rate mu = 1/d per crew), so the
offered load is a = lambda/mu and utilisation is
rho = a/c. The exact probability that a failure must wait
for a free crew is the Erlang C formula, and the mean
queue wait before repair even starts is
Pw / (c*mu - lambda) days, which diverges as rho
approaches 1 and has no steady state at rho >= 1.
Correlated failures break the Poisson premise and make
waits worse, so this is a floor, not a promise. No value
states any real failure rate, repair time, crew count or
requirement.

Aritmética exata M/M/c (Erlang C) sob premissas declaradas,
não afirmação sobre frota, equipe ou região reais. Falhas
que pedem equipe chegam como fluxo de Poisson assumido a
taxa lambda por dia; cada uma das c equipes assumidas
repara num tempo médio assumido de d dias (taxa mu = 1/d
por equipe), logo a carga oferecida é a = lambda/mu e a
utilização é rho = a/c. A probabilidade exata de uma falha
precisar esperar equipe livre é a fórmula de Erlang C, e a
espera média em fila antes de o reparo sequer começar é
Pw / (c*mu - lambda) dias, que diverge quando rho se
aproxima de 1 e não tem regime estacionário com rho >= 1.
Falhas correlacionadas quebram a premissa de Poisson e
pioram a espera, logo isto é piso, não promessa. Nenhum
valor afirma taxa de falha, tempo de reparo, número de
equipes ou exigência reais.

| Assumed failures/year, mean repair / Falhas/ano, reparo médio assumidos | Crews / Equipes | Utilisation rho / Utilização rho | Mean queue wait / Espera média em fila |
| --- | ---: | ---: | ---: |
| 50/year, 7 d / 50/ano, 7 d | 1 | 0.959 / 0,959 | about 163 days / cerca de 163 dias |
| 50/year, 7 d / 50/ano, 7 d | 2 | 0.479 / 0,479 | about 2.09 days / cerca de 2,09 dias |
| 50/year, 7 d / 50/ano, 7 d | 3 | 0.320 / 0,320 | about 0.28 days / cerca de 0,28 dia |
| 100/year, 7 d / 100/ano, 7 d | 2 | 0.959 / 0,959 | about 80 days / cerca de 80 dias |
| 100/year, 7 d / 100/ano, 7 d | 3 | 0.639 / 0,639 | about 2.63 days / cerca de 2,63 dias |
| 100/year, 7 d / 100/ano, 7 d | 5 | 0.384 / 0,384 | about 0.12 days / cerca de 0,12 dia |
| 200/year, 3 d / 200/ano, 3 d | 2 | 0.822 / 0,822 | about 6.25 days / cerca de 6,25 dias |
| 200/year, 3 d / 200/ano, 3 d | 3 | 0.548 / 0,548 | about 0.64 days / cerca de 0,64 dia |

At an assumed 50 failures a year with an assumed 7-day
mean repair, one assumed crew runs at rho about 0.959 and
the mean wait is about 163 days -- the queue, not the
repair, is the outage -- while 2 assumed crews wait about
2.09 days and 3 about 0.28 days. At an assumed 100 a year
and 7 days, 2 assumed crews again sit at rho about 0.959
with about 80 days mean wait, and 5 assumed crews bring
it to about 0.12 days.

Com 50 falhas/ano assumidas e reparo médio assumido de
7 dias, 1 equipe assumida roda a rho cerca de 0,959 e a
espera média e de cerca de 163 dias -- a fila, não o
reparo, é a interrupção --, enquanto 2 equipes assumidas
esperam cerca de 2,09 dias e 3 cerca de 0,28 dia. Com
100/ano assumidas e 7 dias, 2 equipes assumidas voltam a
rho cerca de 0,959 com cerca de 80 dias de espera média,
e 5 equipes assumidas reduzem para cerca de 0,12 dia.

Reading: mean crew capacity equal to demand is not a
repair service. Consequences for the plan: every
repair-time/availability claim declares, per region,
crews available, the resulting utilisation with explicit
headroom, mean and tail queue wait separately from repair
time itself, and a surge plan for simultaneous failures;
a crew sized to the mean is a headline, not a service.

Leitura: capacidade média de equipe igual a demanda não é
serviço de reparo. Consequências para o plano: toda
afirmação de tempo de reparo/disponibilidade declara, por
região, equipes disponiveis, utilização resultante com
folga explicita, espera média e de cauda em fila separada
do tempo de reparo em si, e plano de surto para falhas
simultâneas; equipe dimensionada pela média é manchete,
não serviço.

## Depot travel time / Tempo de deslocamento da base

Exact square-cell geometry under stated premises, not a
claim about any real region, road or depot. Each of k
assumed depots serves an assumed square cell of side
L = sqrt(A/k) km from its centre, and a failed site is
uniformly placed in the cell, so the exact mean distance
to the depot is L*(sqrt(2)+ln(1+sqrt(2)))/6, about
0.3826*L, and the worst case (a corner) is L/sqrt(2),
about 0.7071*L. Road distance is the straight distance
times an assumed circuity factor, and travel time divides
by an assumed effective speed. Real sites cluster, depots
are rarely centred and roads, rivers and season break the
uniform premise, so this is a floor, not a promise. No
value states any real area, depot count, speed or
requirement.

Geometria exata de célula quadrada sob premissas
declaradas, não afirmação sobre região, estrada ou base
reais. Cada uma das k bases assumidas atende uma célula
quadrada assumida de lado L = raiz(A/k) km a partir do
centro, e um sítio falhado uniformemente colocado na
célula fica em média exatamente a
L*(raiz(2)+ln(1+raiz(2)))/6, cerca de 0,3826·L, e no pior
caso (um canto) a L/raiz(2), cerca de 0,7071·L. A
distância rodoviária é a distância reta vezes um fator de
sinuosidade assumido, e o tempo de deslocamento divide
por uma velocidade efetiva assumida. Sítios reais se
agrupam, bases raramente ficam no centro e estradas, rios
e estação quebram a premissa uniforme, logo isto é piso,
não promessa. Nenhum valor afirma área, número de bases,
velocidade ou exigência reais.

Assumed circuity 1.3 and assumed effective speed 50 km/h
throughout. / Sinuosidade assumida de 1,3 e velocidade
efetiva assumida de 50 km/h em toda a tabela.

| Assumed area, depots / Área, bases assumidas | Mean distance / Distância média | Worst distance / Pior distância | Mean travel / Deslocamento médio | Worst travel / Pior deslocamento |
| --- | ---: | ---: | ---: | ---: |
| 100,000 km2, 1 / 100.000 km², 1 | about 121.0 km / cerca de 121,0 km | about 223.6 km / cerca de 223,6 km | about 3.15 h / cerca de 3,15 h | about 5.81 h / cerca de 5,81 h |
| 100,000 km2, 9 / 100.000 km², 9 | about 40.3 km / cerca de 40,3 km | about 74.5 km / cerca de 74,5 km | about 1.05 h / cerca de 1,05 h | about 1.94 h / cerca de 1,94 h |
| 1,000,000 km2, 1 / 1.000.000 km², 1 | about 382.6 km / cerca de 382,6 km | about 707.1 km / cerca de 707,1 km | about 9.95 h / cerca de 9,95 h | about 18.38 h / cerca de 18,38 h |
| 1,000,000 km2, 4 / 1.000.000 km², 4 | about 191.3 km / cerca de 191,3 km | about 353.6 km / cerca de 353,6 km | about 4.97 h / cerca de 4,97 h | about 9.19 h / cerca de 9,19 h |
| 1,000,000 km2, 9 / 1.000.000 km², 9 | about 127.5 km / cerca de 127,5 km | about 235.7 km / cerca de 235,7 km | about 3.32 h / cerca de 3,32 h | about 6.13 h / cerca de 6,13 h |
| 1,000,000 km2, 25 / 1.000.000 km², 25 | about 76.5 km / cerca de 76,5 km | about 141.4 km / cerca de 141,4 km | about 1.99 h / cerca de 1,99 h | about 3.68 h / cerca de 3,68 h |

At an assumed 1,000,000 km2, one assumed depot means
about 9.95 h mean travel (18.38 h worst) before repair
starts; 9 assumed depots still mean about 3.32 h and 25
about 1.99 h. Inverting the mean, that assumed area needs
at least 7 assumed depots for an assumed 4 h mean travel
target, 25 for 2 h and 99 for 1 h: halving mean travel
takes four times the depots, because distance falls only
with sqrt(k).

Com 1.000.000 km² assumidos, 1 base assumida significa
cerca de 9,95 h de deslocamento médio (18,38 h no pior
caso) antes de o reparo começar; 9 bases assumidas ainda
significam cerca de 3,32 h e 25 cerca de 1,99 h.
Invertendo a média, essa área assumida precisa de pelo
menos 7 bases assumidas para meta assumida de 4 h de
deslocamento médio, 25 para 2 h e 99 para 1 h: reduzir o
deslocamento médio à metade exige quatro vezes as bases,
porque a distância cai só com a raiz de k.

Reading: travel distance is charged before repair can
start. Consequences for the plan: every
repair-time/availability claim declares, per region,
depot count and locations, mean and tail travel distance
and time separately from queue and fix, circuity and
effective speed by season, and the fraction of failures
resolved remotely; MTTR without a depot map is a
headline, not a service.

Leitura: a distância de deslocamento é cobrada antes de
o reparo poder começar. Consequências para o plano: toda
afirmação de tempo de reparo/disponibilidade declara, por
região, número e localização das bases, distância e tempo
de deslocamento médios e de cauda separados de fila e
conserto, sinuosidade e velocidade efetiva por estação, e
fração de falhas resolvidas remotamente; MTTR sem mapa de
bases é manchete, não serviço.


## First-time fix and revisits / Conserto na primeira visita e revisitas

Exact geometric arithmetic under stated premises, not a
claim about any real crew, site or fault. Each assumed
visit independently resolves the fault with assumed
probability p and costs the same assumed mean work and
travel as the first, so expected visits are 1/p, the
chance of at least a second visit is 1-p and of at least
a third is (1-p)^2, and crew utilisation sized for one
visit per fault, rho0, becomes rho0/p. Real repeat visits
are not independent -- the faults that survive a first
visit are the hard ones, and a missing spare or wrong
diagnosis repeats -- so this is a floor, not a promise.
No value states any real fix rate, utilisation, travel
time or requirement.

Aritmética geométrica exata sob premissas declaradas, não
afirmação sobre equipe, sítio ou falha reais. Cada visita
assumida resolve a falha independentemente com
probabilidade assumida p e custa o mesmo trabalho e
deslocamento médios assumidos da primeira, logo as
visitas esperadas são 1/p, a chance de pelo menos uma
segunda visita é 1-p e de pelo menos uma terceira é
(1-p)^2, e a utilização de equipe dimensionada para uma
visita por falha, rho0, vira rho0/p. Revisitas reais não
são independentes -- as falhas que sobrevivem à primeira
visita são as difíceis, e sobressalente faltante ou
diagnóstico errado se repete --, logo isto é piso, não
promessa. Nenhum valor afirma taxa de conserto,
utilização, deslocamento ou exigência reais.

Assumed mean travel of 4 h per visit throughout. /
Deslocamento médio assumido de 4 h por visita em toda a
tabela.

| Assumed first-time fix p / Conserto na 1ª visita p assumido | Expected visits / Visitas esperadas | At least 2nd / 3rd visit / Pelo menos 2ª / 3ª visita | Expected travel per fault / Deslocamento esperado por falha | Effective utilisation from assumed 0.60 / 0.80 / Utilização efetiva de 0,60 / 0,80 assumidos |
| --- | ---: | ---: | ---: | ---: |
| 0.95 / 0,95 | about 1.05 / cerca de 1,05 | about 5% / 0.25% / cerca de 5% / 0,25% | about 4.21 h / cerca de 4,21 h | about 0.63 / 0.84 / cerca de 0,63 / 0,84 |
| 0.85 / 0,85 | about 1.18 / cerca de 1,18 | about 15% / 2.25% / cerca de 15% / 2,25% | about 4.71 h / cerca de 4,71 h | about 0.71 / 0.94 / cerca de 0,71 / 0,94 |
| 0.70 / 0,70 | about 1.43 / cerca de 1,43 | about 30% / 9% / cerca de 30% / 9% | about 5.71 h / cerca de 5,71 h | about 0.86 / 1.14 / cerca de 0,86 / 1,14 |
| 0.50 / 0,50 | about 2.00 / cerca de 2,00 | about 50% / 25% / cerca de 50% / 25% | about 8.00 h / cerca de 8,00 h | about 1.20 / 1.60 / cerca de 1,20 / 1,60 |

At an assumed p of 0.70, expected visits are about 1.43
(about 42.9% extra work) and assumed mean travel of 4 h
per visit becomes about 5.71 h per fault; an assumed
base utilisation of 0.80 becomes about 1.14, above 1, so
the repair queue has no steady state at all, while
assumed p of 0.85 already lifts it to about 0.94.
Keeping effective utilisation at or below an assumed
0.80 target needs p at least rho0/0.80, which at assumed
rho0 of 0.80 means a perfect first-time fix.

Com p assumido de 0,70, as visitas esperadas são cerca
de 1,43 (cerca de 42,9% de trabalho extra) e o
deslocamento médio assumido de 4 h por visita vira cerca
de 5,71 h por falha; uma utilização base assumida de
0,80 vira cerca de 1,14, acima de 1, logo a fila de
reparo não tem regime estacionário algum, enquanto p
assumido de 0,85 já a eleva a cerca de 0,94. Manter a
utilização efetiva em no máximo uma meta assumida de
0,80 exige p de pelo menos rho0/0,80, o que com rho0
assumido de 0,80 significa conserto perfeito na primeira
visita.

Reading: a repair not fixed first time is charged again
in full -- travel, queue and crew. Consequences for the
plan: every repair-time/availability claim declares,
per region and fault class, the measured first-time fix
rate, revisit count distribution, causes of revisit
(diagnosis, spare, access, weather), and crew sizing
already divided by that rate; remote diagnosis and
carrying the likely spare are capacity, not convenience.

Leitura: conserto não resolvido na primeira visita é
cobrado de novo por inteiro -- deslocamento, fila e
equipe. Consequências para o plano: toda afirmação de
tempo de reparo/disponibilidade declara, por região e
classe de falha, a taxa medida de conserto na primeira
visita, a distribuição do número de revisitas, as causas
de revisita (diagnóstico, sobressalente, acesso, clima)
e o dimensionamento de equipes já dividido por essa
taxa; diagnóstico remoto e levar o sobressalente provável
são capacidade, não conveniência.

## Repair-time variability / Variabilidade do tempo de reparo

Exact M/G/1 Pollaczek-Khinchine arithmetic under stated
premises, not a claim about any real crew, site or fault.
One assumed crew, assumed Poisson arrivals and assumed
independent repair times with assumed mean E[S] and
coefficient of variation Cs = sd/mean give mean queue
wait Wq = rho/(1-rho) * (1+Cs^2)/2 * E[S], so at fixed
mean and utilisation the wait scales with (1+Cs^2)/2:
0.5 for deterministic repair, 1 for exponential
(Cs = 1, the usual hidden premise) and 2.5 / 5 at
assumed Cs of 2 / 3. Correlated arrivals and repairs
(storms, shared spares, one hard fault class) break the
premises and worsen the wait, so this is a floor, not a
promise. No value states any real repair time,
variability, utilisation or requirement.

Aritmética exata M/G/1 (Pollaczek-Khinchine) sob
premissas declaradas, não afirmação sobre equipe, sítio
ou falha reais. Uma equipe assumida, chegadas de Poisson
assumidas e tempos de reparo independentes assumidos com
média assumida E[S] e coeficiente de variação
Cs = desvio/média dão espera média em fila
Wq = rho/(1-rho) * (1+Cs^2)/2 * E[S], logo a média e a
utilização fixas a espera escala com (1+Cs^2)/2: 0,5
para reparo determinístico, 1 para exponencial
(Cs = 1, a premissa escondida usual) e 2,5/5 com Cs
assumido de 2/3. Chegadas e reparos correlacionados
(temporal, sobressalente compartilhado, uma classe de
falha difícil) quebram as premissas e pioram a espera,
logo isto é piso, não promessa. Nenhum valor afirma
tempo de reparo, variabilidade, utilização ou exigência
reais.

Assumed mean repair of 7 days throughout. / Reparo
médio assumido de 7 dias em toda a tabela.

| Assumed service CV Cs / CV do reparo Cs assumido | Variability factor / Fator de variabilidade | Mean queue wait at assumed utilisation 0.50 / 0.80 / Espera média em fila com utilização assumida de 0,50 / 0,80 | Max utilisation for assumed 7-day mean-wait target / Utilização máxima para meta assumida de 7 dias de espera média |
| --- | ---: | ---: | ---: |
| 0.0 / 0,0 | 0.50 / 0,50 | about 3.50 / 14.00 days / cerca de 3,50 / 14,00 dias | about 0.67 / cerca de 0,67 |
| 0.5 / 0,5 | 0.625 / 0,625 | about 4.38 / 17.50 days / cerca de 4,38 / 17,50 dias | about 0.62 / cerca de 0,62 |
| 1.0 / 1,0 | 1.00 / 1,00 | about 7.00 / 28.00 days / cerca de 7,00 / 28,00 dias | about 0.50 / cerca de 0,50 |
| 2.0 / 2,0 | 2.50 / 2,50 | about 17.50 / 70.00 days / cerca de 17,50 / 70,00 dias | about 0.29 / cerca de 0,29 |
| 3.0 / 3,0 | 5.00 / 5,00 | about 35.00 / 140.00 days / cerca de 35,00 / 140,00 dias | about 0.17 / cerca de 0,17 |

At assumed mean repair of 7 days and assumed utilisation
of 0.80, mean queue wait is about 14 / 28 / 70 / 140
days at assumed Cs of 0 / 1 / 2 / 3 -- the mean repair
never changed, only its spread. Holding mean wait at or
below an assumed 7-day target caps utilisation at about
0.67 deterministic, 0.50 exponential and only about
0.29 / 0.17 at assumed Cs of 2 / 3, so a crew plan sized
from the mean alone silently assumes the exponential
row.

Com reparo médio assumido de 7 dias e utilização
assumida de 0,80, a espera média em fila é de cerca de
14/28/70/140 dias com Cs assumido de 0/1/2/3 — a média
do reparo nunca mudou, só a dispersão. Manter a espera
média em no máximo meta assumida de 7 dias limita a
utilização a cerca de 0,67 determinístico, 0,50
exponencial e só cerca de 0,29/0,17 com Cs assumido de
2/3, logo plano de equipes dimensionado só pela média
assume em silêncio a linha exponencial.

Reading: the same mean repair time with more spread is
a different queue. Consequences for the plan: every
repair-time/availability claim declares, per fault
class, the measured mean and coefficient of variation
(or percentiles) of repair time, not the mean alone,
and sizes crews/utilisation already with the variability
factor; mean MTTR without spread is a headline, not a
service.

Leitura: o mesmo tempo médio de reparo com mais
dispersão é outra fila. Consequências para o plano: toda
afirmação de tempo de reparo/disponibilidade declara,
por classe de falha, média e coeficiente de variação
(ou percentis) do tempo de reparo medidos, não só a
média, e dimensiona equipes/utilização já com o fator de
variabilidade; MTTR médio sem dispersão é manchete, não
serviço.

## Inspection detection delay / Atraso de detecção por inspeção

Exact arithmetic under stated premises, not a claim about
any real site, monitor or fault. An assumed fault occurs
uniformly inside an assumed inspection interval of T days
and each assumed inspection detects it independently with
assumed probability q, so mean detection delay is
T * (1/q - 1/2): T/2 with perfect detection, plus one
whole extra interval per missed inspection. Faults
clustered just after an inspection, inspections skipped
in bad weather and detection probability that depends on
fault class break the premises and worsen the delay, so
this is a floor, not a promise. No value states any real
interval, detection probability, MTBF, repair time or
requirement.

Aritmética exata sob premissas declaradas, não afirmação
sobre sítio, monitor ou falha reais. Falha assumida
ocorrendo uniformemente num intervalo de inspeção
assumido de T dias e cada inspeção assumida detectando
independentemente com probabilidade assumida q dão atraso
médio de detecção T × (1/q − 1/2): T/2 com detecção
perfeita, mais um intervalo inteiro por inspeção que não
vê a falha. Falhas agrupadas logo após a inspeção,
inspeções puladas por clima e probabilidade de detecção
dependente da classe de falha quebram as premissas e
pioram o atraso, logo isto é piso, não promessa. Nenhum
valor afirma intervalo, probabilidade de detecção, MTBF,
reparo ou exigência reais.

Assumed MTBF of 365 days and assumed mean repair of
7 days throughout. / MTBF assumido de 365 dias e reparo
médio assumido de 7 dias em toda a tabela.

| Assumed inspection interval / Intervalo de inspeção assumido | Mean detection delay at assumed q = 1 / 0.9 / 0.5 / Atraso médio de detecção com q assumido de 1 / 0,9 / 0,5 | Availability at assumed q = 1 / 0.9 / 0.5 / Disponibilidade com q assumido de 1 / 0,9 / 0,5 |
| --- | ---: | ---: |
| 1 day / 1 dia | 0.50 / about 0.61 / 1.50 days / 0,50 / cerca de 0,61 / 1,50 dias | about 97.99% / 97.96% / 97.72% / cerca de 97,99% / 97,96% / 97,72% |
| 7 days / 7 dias | 3.50 / about 4.28 / 10.50 days / 3,50 / cerca de 4,28 / 10,50 dias | about 97.20% / 97.00% / 95.43% / cerca de 97,20% / 97,00% / 95,43% |
| 30 days / 30 dias | 15.00 / about 18.33 / 45.00 days / 15,00 / cerca de 18,33 / 45,00 dias | about 94.32% / 93.51% / 87.53% / cerca de 94,32% / 93,51% / 87,53% |
| 90 days / 90 dias | 45.00 / 55.00 / 135.00 days / 45,00 / 55,00 / 135,00 dias | about 87.53% / 85.48% / 71.99% / cerca de 87,53% / 85,48% / 71,99% |

At assumed monthly inspection, mean detection delay is
15.00 days even with perfect detection, about 18.33 days
at assumed q = 0.9 and 45.00 days at assumed q = 0.5 --
detection alone exceeds the assumed 7-day mean repair, so
availability falls to about 94.32% / 87.53% before any
queue, travel or repair inefficiency. Holding mean delay
at or below an assumed 1-day target caps the interval at
2.00 days with q = 1, about 1.64 days at assumed q = 0.9
and about 0.67 day at assumed q = 0.5.

Com inspeção mensal assumida, o atraso médio de detecção
é de 15,00 dias mesmo com detecção perfeita, cerca de
18,33 dias com q assumido de 0,9 e 45,00 dias com q
assumido de 0,5 — só a detecção já supera o reparo médio
assumido de 7 dias, logo a disponibilidade cai para cerca
de 94,32%/87,53% antes de qualquer fila, deslocamento ou
ineficiência de conserto. Manter o atraso médio em no
máximo meta assumida de 1 dia limita o intervalo a 2,00
dias com q = 1, cerca de 1,64 dia com q assumido de 0,9 e
cerca de 0,67 dia com q assumido de 0,5.

Reading: an undetected fault is downtime that no repair
statistic sees. Consequences for the plan: every
repair-time/availability claim declares, per site and
fault class, whether detection is continuous or by
inspection, the interval, the measured per-inspection
detection probability and the resulting mean delay
separated from queue, travel and repair; MTTR that starts
only when someone notices is a headline, not a service.

Leitura: falha não detectada é indisponibilidade que
nenhuma estatística de reparo vê. Consequências para o
plano: toda afirmação de tempo de reparo/disponibilidade
declara, por classe de sítio e de falha, se a detecção é
contínua ou por inspeção, o intervalo, a probabilidade de
detecção medida por inspeção e o atraso médio resultante
separado de fila, deslocamento e conserto; MTTR que
começa só quando alguém percebe é manchete, não serviço.

## Preventive replacement / Substituição preventiva

Deterministic numerical integration (Simpson) under stated
premises, not a claim about any real component. Lifetime is
assumed Weibull with scale 365 days and shape beta; a part
is replaced at assumed age T or on failure, whichever comes
first, with assumed planned downtime of 1 day and assumed
unplanned repair of 7 days. Scale is held fixed, so mean
life differs by shape and each shape is compared only with
its own no-preventive baseline. Real hazard may mix infant
mortality, random faults and wear-out by component, and
replacement can introduce installation faults, so this is
a screening rule, not a maintenance promise. No value
states any real lifetime, shape, interval or requirement.

Integração numérica determinística (Simpson) sob premissas
declaradas, não afirmação sobre componente real. A vida é
Weibull assumida com escala de 365 dias e forma beta; a
peça é substituída na idade assumida T ou na falha, o que
vier primeiro, com indisponibilidade programada assumida
de 1 dia e reparo não programado assumido de 7 dias. A
escala é fixa, logo a vida média difere por forma e cada
forma é comparada só com sua própria base sem preventiva.
O risco real pode misturar mortalidade infantil, falhas
aleatórias e desgaste por componente, e a substituição
pode introduzir falhas de instalação, logo isto é regra
de triagem, não promessa de manutenção. Nenhum valor
afirma vida, forma, intervalo ou exigência reais.

| Assumed Weibull shape / Forma de Weibull assumida | No preventive: availability / failures per year / Sem preventiva: disponibilidade / falhas por ano | Replace at assumed 90 / 180 / 365 days: availability / Substituir aos 90 / 180 / 365 dias assumidos: disponibilidade | Failures per year at assumed 90 / 180 / 365 days / Falhas por ano aos 90 / 180 / 365 dias assumidos |
| --- | ---: | ---: | ---: |
| 0.5 | about 99.05% / 0.50 / cerca de 99,05% / 0,50 | about 95.11% / 96.60% / 97.58% / cerca de 95,11% / 96,60% / 97,58% | about 2.09 / 1.56 / 1.17 / cerca de 2,09 / 1,56 / 1,17 |
| 1 (memoryless / sem memória) | about 98.12% / 0.98 / cerca de 98,12% / 0,98 | about 97.18% / 97.71% / 97.97% / cerca de 97,18% / 97,71% / 97,97% | about 0.97 / 0.98 / 0.98 / cerca de 0,97 / 0,98 / 0,98 |
| 2 | about 97.88% / 1.10 / cerca de 97,88% / 1,10 | about 98.49% / 98.64% / 98.27% / cerca de 98,49% / 98,64% / 98,27% | about 0.24 / 0.47 / 0.83 / cerca de 0,24 / 0,47 / 0,83 |
| 3 | about 97.90% / 1.10 / cerca de 97,90% / 1,10 | about 98.80% / 99.05% / 98.40% / cerca de 98,80% / 99,05% / 98,40% | about 0.06 / 0.23 / 0.77 / cerca de 0,06 / 0,23 / 0,77 |

At assumed shape 1, replacement every assumed 90 days
leaves failures at about 0.97/year against about 0.98/year
with none, while adding about 3.48 planned
replacements/year and cutting availability from about
98.12% to about 97.18%: a memoryless part is not made
younger by replacement. At assumed shape 3, replacement
at assumed 180 days cuts failures from about 1.10/year to
about 0.23/year and raises availability to about 99.05%,
but assumed 90 days is already too often (about 98.80%).

Com forma assumida 1, substituir a cada 90 dias assumidos
deixa as falhas em cerca de 0,97/ano contra cerca de
0,98/ano sem preventiva, somando cerca de 3,48
substituições programadas/ano e cortando a disponibilidade
de cerca de 98,12% para cerca de 97,18%: peça sem memória
não fica mais jovem ao ser substituída. Com forma
assumida 3, substituir aos 180 dias assumidos corta as
falhas de cerca de 1,10/ano para cerca de 0,23/ano e
eleva a disponibilidade a cerca de 99,05%, mas 90 dias
assumidos já é frequente demais (cerca de 98,80%).

Reading: preventive replacement is a wear-out tool, not a
general reliability ritual. Consequences for the plan:
every preventive-replacement interval declares the measured
hazard shape by component class, the planned downtime it
spends and the failure rate it is expected to remove
against its own no-preventive baseline; where hazard is
flat or falling, the budget goes to monitoring, spares and
repair instead.

Leitura: substituição preventiva é ferramenta contra
desgaste, não ritual geral de confiabilidade.
Consequências para o plano: todo intervalo de substituição
preventiva declara a forma do risco medida por classe de
componente, a indisponibilidade programada que gasta e a
taxa de falha que deve remover contra sua própria base sem
preventiva; onde o risco é plano ou decrescente, o
orçamento vai para monitoramento, sobressalentes e reparo.

## Spare pooling / Agrupamento de sobressalentes

Exact square-root arithmetic under stated premises, not a
claim about any real stock. Lead-time demand per site is
assumed Poisson-like with assumed mean 4 units, so its
standard deviation is 2, and safety stock is the assumed
normal-approximation z of about 1.645 (about 95% cycle
service) times that deviation: about 3.29 units per site
held separately. Pooling n sites with assumed pairwise
demand correlation rho gives pooled safety stock of
z * 2 * sqrt(n * (1 + (n - 1) * rho)). Units are
continuous; integer rounding, repair pipelines,
obsolescence and transport cost are excluded. No value
states any real demand, correlation, service level or
requirement.

Aritmética exata de raiz quadrada sob premissas
declaradas, não afirmação sobre estoque real. A demanda
no prazo de reposição por sítio é assumida tipo Poisson
com média assumida de 4 unidades, logo desvio-padrão 2, e
o estoque de segurança é o z assumido de aproximação
normal de cerca de 1,645 (cerca de 95% de serviço por
ciclo) vezes esse desvio: cerca de 3,29 unidades por
sítio em estoque separado. Agrupar n sítios com
correlação assumida rho entre demandas dá estoque
agrupado de z * 2 * sqrt(n * (1 + (n - 1) * rho)).
Unidades são contínuas; arredondamento inteiro, pipeline
de reparo, obsolescência e custo de transporte ficam
fora. Nenhum valor afirma demanda, correlação, nível de
serviço ou exigência reais.

| Assumed sites / Sítios assumidos | Separate safety stock / Estoque de segurança separado | Pooled at assumed correlation 0 / 0.2 / 0.5 / 1 / Agrupado com correlação assumida 0 / 0,2 / 0,5 / 1 | Saving at assumed correlation 0 / 0.5 / 1 / Economia com correlação assumida 0 / 0,5 / 1 |
| ---: | ---: | ---: | ---: |
| 1 | about 3.29 / cerca de 3,29 | about 3.29 / 3.29 / 3.29 / 3.29 / cerca de 3,29 / 3,29 / 3,29 / 3,29 | about 0.0% / 0.0% / 0.0% / cerca de 0,0% / 0,0% / 0,0% |
| 4 | about 13.16 / cerca de 13,16 | about 6.58 / 8.32 / 10.40 / 13.16 / cerca de 6,58 / 8,32 / 10,40 / 13,16 | about 50.0% / 20.9% / 0.0% / cerca de 50,0% / 20,9% / 0,0% |
| 9 | about 29.61 / cerca de 29,61 | about 9.87 / 15.91 / 22.07 / 29.61 / cerca de 9,87 / 15,91 / 22,07 / 29,61 | about 66.7% / 25.5% / 0.0% / cerca de 66,7% / 25,5% / 0,0% |
| 25 | about 82.24 / cerca de 82,24 | about 16.45 / 39.61 / 59.31 / 82.24 / cerca de 16,45 / 39,61 / 59,31 / 82,24 | about 80.0% / 27.9% / 0.0% / cerca de 80,0% / 27,9% / 0,0% |

At assumed correlation 0, pooling assumed 9 sites cuts
safety stock from about 29.61 to about 9.87 units; at
assumed correlation 0.5 the saving falls to about 25.5%,
and at assumed correlation 1 -- every site needs the part
at once, as in a common-cause event -- it is exactly
zero. Pooling also lengthens the trip from stock to site:
with independent demand and an assumed pooled lead time
4 times the local one, assumed 9 sites keep only about a
33.3% saving (ratio sqrt(4/9) = 2/3) and break even when
the multiplier reaches 9.

Com correlação assumida 0, agrupar 9 sítios assumidos
corta o estoque de segurança de cerca de 29,61 para
cerca de 9,87 unidades; com correlação assumida 0,5 a
economia cai para cerca de 25,5%, e com correlação
assumida 1 -- todos os sítios precisam da peça ao mesmo
tempo, como num evento de causa comum -- ela é
exatamente zero. Agrupar também alonga o trajeto do
estoque ao sítio: com demanda independente e prazo
agrupado assumido 4 vezes o local, 9 sítios assumidos
mantêm só cerca de 33,3% de economia (razão
sqrt(4/9) = 2/3) e empatam quando o multiplicador
chega a 9.

Reading: pooling is a bet on independence, and the events
that stress a resilient network are exactly the correlated
ones. Consequences for the plan: every pooled-stock claim
declares the measured demand correlation between sites
(including common-cause and seasonal co-movement), the
pooled lead time from stock to site against the local one
and the service level held fixed in the comparison; stock
for correlated failure modes stays local or is sized at
the correlated figure, never at the independent one.

Leitura: agrupar é apostar na independência, e os
eventos que estressam uma rede resiliente são justamente
os correlacionados. Consequências para o plano: toda
afirmação de estoque agrupado declara a correlação de
demanda medida entre sítios (incluindo causa comum e
comovimento sazonal), o prazo agrupado do estoque ao
sítio contra o local e o nível de serviço mantido fixo
na comparação; estoque para modos de falha
correlacionados fica local ou é dimensionado pelo número
correlacionado, nunca pelo independente.

## Spare obsolescence and shelf ageing / Obsolescência e envelhecimento de prateleira de sobressalentes

Exact Poisson and exponential arithmetic under stated
premises, not a claim about any real part. Demand for one
part is assumed Poisson at an assumed 1 unit per year, so
over an assumed horizon H the mean demand is H units and a
final (lifetime) buy of s units, with no replenishment
after production ends, suffices with probability P(N <= s).
Separately, a stored spare is assumed to stay usable with
exponential survival of assumed mean shelf life 7 years.
No value states any real demand, horizon, shelf life or
requirement.

Aritmética exata de Poisson e exponencial sob premissas
declaradas, não afirmação sobre peça real. A demanda de
uma peça é assumida Poisson a 1 unidade assumida por ano,
logo sobre um horizonte assumido H a demanda média é H
unidades e uma compra final (para toda a vida) de s
unidades, sem reposição após o fim da produção, basta com
probabilidade P(N <= s). Separadamente, um sobressalente
guardado é assumido utilizável com sobrevivência
exponencial de vida de prateleira média assumida de 7
anos. Nenhum valor afirma demanda, horizonte, vida de
prateleira ou exigência reais.

| Assumed horizon / Horizonte assumido | Mean demand / Demanda média | Sufficiency of assumed stock of 10 / Suficiência do estoque assumido de 10 | Stock for assumed 95% sufficiency / Estoque para suficiência assumida de 95% |
| ---: | ---: | ---: | ---: |
| 5 years / 5 anos | 5 units / 5 unidades | about 98.6% / cerca de 98,6% | 9 units / 9 unidades |
| 10 years / 10 anos | 10 units / 10 unidades | about 58.3% / cerca de 58,3% | 15 units / 15 unidades |
| 20 years / 20 anos | 20 units / 20 unidades | about 1.1% / cerca de 1,1% | 28 units / 28 unidades |
| 30 years / 30 anos | 30 units / 30 unidades | about 0.0% / cerca de 0,0% | 39 units / 39 unidades |

Stocking the mean is a coin flip: an assumed 10 units over
an assumed 10 years run out about 41.7% of the time, and
the buffer above the mean for assumed 95% sufficiency
grows in units (5, 8 and 9 extra units at assumed 10, 20
and 30 years) even as it shrinks as a share.

Estocar a média é cara ou coroa: 10 unidades assumidas
para 10 anos assumidos faltam cerca de 41,7% das vezes, e
a margem acima da média para suficiência assumida de 95%
cresce em unidades (5, 8 e 9 unidades extras a 10, 20 e
30 anos assumidos) mesmo encolhendo como fração.

| Assumed storage / Armazenamento assumido | One spare usable / Um sobressalente utilizável | At least one of assumed 3 same-age spares usable / Pelo menos um de 3 sobressalentes assumidos da mesma idade utilizável |
| ---: | ---: | ---: |
| 0 years / 0 anos | about 100.0% / cerca de 100,0% | about 100.0% / cerca de 100,0% |
| 3 years / 3 anos | about 65.1% / cerca de 65,1% | about 95.8% / cerca de 95,8% |
| 7 years / 7 anos | about 36.8% / cerca de 36,8% | about 74.7% / cerca de 74,7% |
| 14 years / 14 anos | about 13.5% / cerca de 13,5% | about 35.4% / cerca de 35,4% |

A spare also ages on the shelf -- batteries, capacitors,
seals and firmware compatibility do not wait. Shared
storage conditions correlate that ageing, so the assumed
independence of same-age spares is a floor on the risk,
not a promise.

Um sobressalente também envelhece na prateleira --
baterias, capacitores, vedações e compatibilidade de
firmware não esperam. Condições de armazenamento
compartilhadas correlacionam esse envelhecimento, logo a
independência assumida de sobressalentes da mesma idade é
piso de risco, não promessa.

Reading: decades of availability are not bought once and
forgotten on the shelf. Consequences for the plan: every
long-term stock claim declares, per critical part, the
support horizon and production end date, final-buy demand
and sufficiency against that horizon, the age and shelf
life of stored spares with rotation and periodic testing,
and a redesign or substitution plan for when the part
leaves production.

Leitura: disponibilidade de décadas não se compra uma vez
e se esquece na prateleira. Consequências para o plano:
toda afirmação de estoque de longo prazo declara, por
peça crítica, o horizonte de suporte e a data de fim de
produção, a demanda e a suficiência da compra final
contra esse horizonte, a idade e a vida de prateleira dos
sobressalentes guardados com rotação e teste periódico, e
um plano de redesenho ou substituição para quando a peça
sair de linha.

## Integer spare stock and rounding / Estoque inteiro de sobressalentes e arredondamento

Exact Poisson arithmetic under stated premises, not a claim
about any real part, site or supplier. Lead-time demand at
one site is assumed Poisson with assumed mean mu, and the
usual continuous stock formula mu + z*sqrt(mu) with assumed
z of 1.645 (nominally about 95% under a normal premise)
rarely lands on a whole unit, but shelves hold whole units.
No value states any real demand, service level, stock or
requirement.

Aritmética exata de Poisson sob premissas declaradas, não
afirmação sobre peça, sítio ou fornecedor reais. A demanda
no prazo de reposição em um sítio é assumida Poisson com
média assumida mu, e a fórmula usual de estoque contínuo
mu + z*sqrt(mu) com z assumido de 1,645 (nominalmente cerca
de 95% sob premissa normal) raramente cai em unidade
inteira, mas prateleiras guardam unidades inteiras. Nenhum
valor afirma demanda, nível de serviço, estoque ou
exigência reais.

| Assumed mean lead demand per site / Demanda média assumida no prazo por sítio | Continuous stock / Estoque contínuo | Ceiling stock and service / Estoque teto e serviço | Floor stock and service / Estoque piso e serviço |
| ---: | ---: | ---: | ---: |
| 0.2 units / 0,2 unidades | about 0.94 units / cerca de 0,94 unidades | 1 unit, about 98.2% / 1 unidade, cerca de 98,2% | 0 units, about 81.9% / 0 unidades, cerca de 81,9% |
| 1 unit / 1 unidade | about 2.65 units / cerca de 2,65 unidades | 3 units, about 98.1% / 3 unidades, cerca de 98,1% | 2 units, about 92.0% / 2 unidades, cerca de 92,0% |
| 4 units / 4 unidades | about 7.29 units / cerca de 7,29 unidades | 8 units, about 97.9% / 8 unidades, cerca de 97,9% | 7 units, about 94.9% / 7 unidades, cerca de 94,9% |

At assumed mu of 0.2 one whole unit is a service swing of
about 16 points and no stock level delivers the nominal
95%: the nominal service level is not purchasable at small
demand, only the step above or below it.

A mu assumido de 0,2, uma unidade inteira é um salto de
serviço de cerca de 16 pontos e nenhum nível de estoque
entrega os 95% nominais: o nível de serviço nominal não é
comprável com demanda pequena, só o degrau acima ou abaixo
dele.

| Assumed case / Caso assumido | Separate ceiling total / Total teto separado | Separate continuous total / Total contínuo separado | Pooled ceiling (assumed independence) / Teto agrupado (independência assumida) | Pooled service / Serviço agrupado |
| --- | ---: | ---: | ---: | ---: |
| 25 sites, mu 1 / 25 sítios, mu 1 | 75 units / 75 unidades | about 66.1 units / cerca de 66,1 unidades | 34 units / 34 unidades | about 96.6% / cerca de 96,6% |
| 25 sites, mu 4 / 25 sítios, mu 4 | 200 units / 200 unidades | about 182.3 units / cerca de 182,3 unidades | 117 units / 117 unidades | about 95.7% / cerca de 95,7% |
| 9 sites, mu 0.2 / 9 sítios, mu 0,2 | 9 units / 9 unidades | about 8.4 units / cerca de 8,4 unidades | 5 units / 5 unidades | about 99.0% / cerca de 99,0% |

Budgeting the continuous figure underfunds every separate
shelf: assumed 25 sites at assumed mu of 1 need 75 whole
units against about 66.1 continuous (about 13.4% more),
while pooling them needs 34 against about 33.2 continuous
(about 2.3% more) -- granularity is paid per shelf, 25
times separately and once pooled. It is not monotonic:
pooling assumed 9 sites at assumed mu of 0.2 lands at
about 4.01 continuous units, so the ceiling of 5 costs
about 24.8% over the continuous figure. Correlated demand
breaks the pooled premise as before.

Orçar o número contínuo subfinancia cada prateleira
separada: 25 sítios assumidos a mu assumido de 1 precisam
de 75 unidades inteiras contra cerca de 66,1 contínuas
(cerca de 13,4% mais), enquanto agrupá-los pede 34 contra
cerca de 33,2 contínuas (cerca de 2,3% mais) -- a
granularidade é paga por prateleira, 25 vezes no separado
e uma no agrupado. Ela não é monotônica: agrupar 9 sítios
assumidos a mu assumido de 0,2 cai em cerca de 4,01
unidades contínuas, logo o teto de 5 custa cerca de 24,8%
sobre o número contínuo. Demanda correlacionada quebra a
premissa agrupada como antes.

Reading: a fractional spare is a budgeting fiction.
Consequences for the plan: every stock and budget claim
states whole units per shelf, the rounding rule, and the
actual Poisson service the integer stock delivers against
the nominal target -- never the continuous figure alone --
and pooled comparisons price granularity once against
paying it at every site.

Leitura: sobressalente fracionário é ficção orçamentária.
Consequências para o plano: toda afirmação de estoque e
orçamento declara unidades inteiras por prateleira, a
regra de arredondamento e o serviço Poisson real que o
estoque inteiro entrega contra a meta nominal -- nunca só
o número contínuo -- e comparações agrupadas precificam a
granularidade uma vez contra pagá-la em cada sítio.

## Lead-time variability and spare stock / Variabilidade do prazo de reposição e estoque de sobressalentes

Exact compound-Poisson arithmetic under stated premises, not a
claim about any real part, site or supplier. Demand during
replenishment is assumed Poisson at a fixed rate over a lead
time assumed gamma-distributed with assumed coefficient of
variation CV, so demand in the lead time is negative-binomial
with assumed mean mu and variance mu + mu^2 * CV^2: the first
term is demand randomness, the second is lead-time randomness
and it grows with mu squared. No value states any real demand,
lead time, stock or requirement.

Aritmética exata de Poisson composto sob premissas declaradas,
não afirmação sobre peça, sítio ou fornecedor reais. A demanda
durante a reposição é assumida Poisson a taxa fixa sobre um
prazo assumido com distribuição gama e coeficiente de variação
CV assumido, logo a demanda no prazo é binomial negativa com
média assumida mu e variância mu + mu^2 * CV^2: o primeiro
termo é a aleatoriedade da demanda, o segundo é a do prazo e
cresce com mu ao quadrado. Nenhum valor afirma demanda, prazo,
estoque ou exigência reais.

| Assumed mean lead demand / Demanda média assumida no prazo | Assumed lead-time CV / CV assumido do prazo | Lead-time share of variance / Parcela do prazo na variância | Safety-stock factor vs fixed lead / Fator do estoque de segurança vs prazo fixo | Service of fixed-lead stock / Serviço do estoque de prazo fixo | Exact stock for assumed 95% / Estoque exato para 95% assumidos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 units / 4 unidades | 0.5 / 0,5 | about 50.0% / cerca de 50,0% | about 1.41x / cerca de 1,41x | about 92.7% / cerca de 92,7% | 9 units / 9 unidades |
| 4 units / 4 unidades | 1.0 / 1,0 | about 80.0% / cerca de 80,0% | about 2.24x / cerca de 2,24x | about 86.6% / cerca de 86,6% | 13 units / 13 unidades |
| 12 units / 12 unidades | 0.25 / 0,25 | about 42.9% / cerca de 42,9% | about 1.32x / cerca de 1,32x | about 91.3% / cerca de 91,3% | 20 units / 20 unidades |
| 12 units / 12 unidades | 0.5 / 0,5 | about 75.0% / cerca de 75,0% | about 2.00x / cerca de 2,00x | about 83.8% / cerca de 83,8% | 25 units / 25 unidades |
| 12 units / 12 unidades | 1.0 / 1,0 | about 92.3% / cerca de 92,3% | about 3.61x / cerca de 3,61x | about 78.2% / cerca de 78,2% | 37 units / 37 unidades |

The lead-time term passes the demand term once assumed mu
exceeds 1 / CV^2 -- above 16 at assumed CV of 0.25, above 4 at
0.5 and above 1 at 1.0 -- so variability owns the variance
exactly for the high-demand parts, not the slow ones. Stock
sized for a fixed lead time (18 units at assumed mu of 12)
delivers only about 91.3%, 83.8% and 78.2% service at assumed
CV of 0.25, 0.5 and 1.0 against the assumed 95% target.

O termo do prazo passa o termo da demanda quando mu assumido
excede 1 / CV^2 -- acima de 16 a CV assumido de 0,25, acima
de 4 a 0,5 e acima de 1 a 1,0 --, logo a variabilidade é dona
da variância justamente nas peças de alta demanda, não nas
lentas. Estoque dimensionado para prazo fixo (18 unidades a
mu assumido de 12) entrega só cerca de 91,3%, 83,8% e 78,2%
de serviço a CV assumido de 0,25, 0,5 e 1,0 contra a meta
assumida de 95%.

Even correcting the variance is not enough at high CV: at
assumed mu of 12 and assumed CV of 1.0 the variance-corrected
normal formula (assumed z of 1.645) gives about 32.5 continuous
units, ceiling 33, delivering only about 93.4% -- the exact
negative-binomial stock for the assumed 95% target is 37
units, because the skewed tail is not normal.

Nem corrigir a variância basta com CV alto: a mu assumido de
12 e CV assumido de 1,0, a fórmula normal com variância
corrigida (z assumido de 1,645) dá cerca de 32,5 unidades
contínuas, teto de 33, entregando só cerca de 93,4% -- o
estoque exato binomial negativo para a meta assumida de 95%
é de 37 unidades, porque a cauda assimétrica não é normal.

Reading: a mean lead time quoted without its spread
under-stocks the parts that fail most. Consequences for the
plan: every replenishment claim states the lead-time mean and
its coefficient of variation (or percentiles) per part class,
the variance split between demand and lead time, and stock
from the exact compound distribution at high CV -- never the
fixed-lead-time Poisson figure alone -- and supplier lead-time
spread is priced as stock, since halving CV can free more
shelf than halving mean lead time at high mu.

Leitura: prazo médio cotado sem sua dispersão subestoca as
peças que mais falham. Consequências para o plano: toda
afirmação de reposição declara média e coeficiente de variação
do prazo (ou percentis) por classe de peça, a divisão da
variância entre demanda e prazo e o estoque da distribuição
composta exata com CV alto -- nunca só o número Poisson de
prazo fixo -- e a dispersão do prazo do fornecedor é precificada
como estoque, pois reduzir o CV à metade pode liberar mais
prateleira que reduzir o prazo médio à metade com mu alto.

## Repairable-spare repair pipeline / Pipeline de reparo de sobressalente reparável

Exact Poisson arithmetic under stated premises (Palm's
theorem), not a claim about any real part, site or repair
shop. Failures are assumed Poisson at an assumed fleet rate
and each failed unit returns after an assumed mean repair
turnaround, with repair capacity assumed ample, so the
number of units in the repair pipeline is Poisson with
assumed mean mu = rate x turnaround / 365. Only the mean
turnaround enters, not its spread, until finite repair
capacity adds a queue. No value states any real failure
rate, turnaround, stock or requirement.

Aritmética exata de Poisson sob premissas declaradas
(teorema de Palm), não afirmação sobre peça, sítio ou
oficina reais. As falhas são assumidas Poisson a uma taxa
assumida da frota e cada unidade falha retorna após um
prazo médio assumido de reparo, com capacidade de reparo
assumida ampla, logo o número de unidades no pipeline de
reparo é Poisson com média assumida mu = taxa x prazo / 365.
Só o prazo médio entra, não sua dispersão, até capacidade
finita de reparo somar fila. Nenhum valor afirma taxa de
falha, prazo, estoque ou exigência reais.

| Assumed failures per year / Falhas assumidas por ano | Assumed turnaround / Prazo assumido de retorno | Mean units in pipeline / Unidades médias no pipeline | Stock for assumed 95% / Estoque para 95% assumidos | Stock for 99% / Estoque para 99% | Service of stock sized at assumed 30 days / Serviço do estoque dimensionado a 30 dias assumidos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 / 50 | 30 days / 30 dias | about 4.11 / cerca de 4,11 | 8 units / 8 unidades | 9 units / 9 unidades | about 97.5% / cerca de 97,5% |
| 50 / 50 | 60 days / 60 dias | about 8.22 / cerca de 8,22 | 13 units / 13 unidades | 16 units / 16 unidades | about 56.2% / cerca de 56,2% |
| 50 / 50 | 90 days / 90 dias | about 12.33 / cerca de 12,33 | 18 units / 18 unidades | 21 units / 21 unidades | about 13.5% / cerca de 13,5% |
| 50 / 50 | 180 days / 180 dias | about 24.66 / cerca de 24,66 | 33 units / 33 unidades | 37 units / 37 unidades | about 0.0% / cerca de 0,0% |
| 10 / 10 | 90 days / 90 dias | about 2.47 / cerca de 2,47 | 5 units / 5 unidades | 7 units / 7 unidades | about 76.5% / cerca de 76,5% |

Doubling turnaround costs exactly what doubling the
failure rate costs, because only their product enters mu:
halving assumed turnaround from 90 to 45 days at an assumed
50 failures a year cuts the assumed-95% stock from 18 to 10
units, freeing 8 spares without touching reliability.

Dobrar o prazo custa exatamente o que dobrar a taxa de
falha custa, porque só o produto dos dois entra em mu:
reduzir o prazo assumido de 90 para 45 dias, a 50
falhas/ano assumidas, corta o estoque de 95% assumidos de
18 para 10 unidades, liberando 8 sobressalentes sem tocar
na confiabilidade.

Stock frozen at the 8 units sized for assumed 30 days
delivers no-backorder service of only about 56.2% at an
assumed 60 days and about 13.5% at an assumed 90 days, with
about 1.24 and 4.47 expected backorders -- sites waiting
empty -- against about 0.04 at the design point; that stock
holds the assumed 95% target only up to an assumed mean
turnaround of about 34.3 days.

Estoque congelado nas 8 unidades dimensionadas para 30
dias assumidos entrega só cerca de 56,2% sem falta a 60
dias assumidos e cerca de 13,5% a 90 dias assumidos, com
cerca de 1,24 e 4,47 faltas esperadas -- sítios esperando
vazios -- contra cerca de 0,04 no ponto de projeto; esse
estoque segura a meta assumida de 95% só até prazo médio
assumido de cerca de 34,3 dias.

Reading: the shelf is bought with turnaround.
Consequences for the plan: every repairable-spare claim
states fleet failure rate, mean turnaround (transport,
queue, repair and test included), mean units in the
pipeline, stock and expected backorders, and a repair
contract without a turnaround budget silently spends the
shelf -- turnaround is priced as stock, and finite repair
capacity, which breaks the mean-only result, is declared
separately.

Leitura: a prateleira é comprada com prazo de retorno.
Consequências para o plano: toda afirmação de
sobressalente reparável declara taxa de falha da frota,
prazo médio de retorno (transporte, fila, reparo e teste
incluídos), unidades médias no pipeline, estoque e faltas
esperadas, e contrato de reparo sem orçamento de prazo
gasta a prateleira em silêncio -- prazo é precificado como
estoque, e capacidade finita de reparo, que quebra o
resultado de só a média importar, é declarada à parte.

## Repair condemnation / Condenação no reparo

Exact Poisson arithmetic under stated premises, not a claim
about any real part or repair shop. Failures are assumed
Poisson at an assumed fleet rate; an assumed fraction p of
failed units is condemned beyond repair and replaced by a
new unit after an assumed procurement lead, while the rest
return after an assumed mean repair turnaround. Thinning a
Poisson stream keeps both streams Poisson, so units absent
from the shelf are Poisson with assumed mean
mu = rate/365 x ((1-p) x repair days + p x new-unit days):
condemnation swaps the short repair loop for the long
procurement loop. No value states any real condemnation
rate, lead time, cost or requirement.

Aritmética exata de Poisson sob premissas declaradas, não
afirmação sobre peça ou oficina reais. As falhas são
assumidas Poisson a uma taxa assumida da frota; uma fração
assumida p das unidades falhas é condenada além do reparo e
substituída por unidade nova após prazo assumido de compra,
enquanto o restante retorna após prazo médio assumido de
reparo. Afinar um fluxo de Poisson mantém os dois fluxos
Poisson, logo as unidades fora da prateleira são Poisson com
média assumida mu = taxa/365 x ((1-p) x dias de reparo
+ p x dias de compra): a condenação troca o laço curto do
reparo pelo laço longo da compra. Nenhum valor afirma taxa
de condenação, prazo, custo ou exigência reais.

| Assumed condemned fraction p / Fração assumida condenada p | Mean units in pipeline / Unidades médias no pipeline | Stock for assumed 95% / Estoque para 95% assumidos | New units per year / Unidades novas por ano | New units in assumed 20 years / Unidades novas em 20 anos assumidos | Service of stock sized at assumed p = 0.05 / Serviço do estoque dimensionado a p assumido = 0,05 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 / 0 | about 4.11 / cerca de 4,11 | 8 units / 8 unidades | 0 / 0 | 0 / 0 | about 99.0% / cerca de 99,0% |
| 0.05 / 0,05 | about 5.14 / cerca de 5,14 | 9 units / 9 unidades | 2.5 / 2,5 | 50 / 50 | about 96.3% / cerca de 96,3% |
| 0.10 / 0,10 | about 6.16 / cerca de 6,16 | 10 units / 10 unidades | 5 / 5 | 100 / 100 | about 90.4% / cerca de 90,4% |
| 0.20 / 0,20 | about 8.22 / cerca de 8,22 | 13 units / 13 unidades | 10 / 10 | 200 / 200 | about 68.9% / cerca de 68,9% |
| 0.40 / 0,40 | about 12.33 / cerca de 12,33 | 18 units / 18 unidades | 20 / 20 | 400 / 400 | about 21.5% / cerca de 21,5% |

Assumed premises behind the table: 50 failures a year,
30-day mean repair turnaround, 180-day new-unit lead.
A unit survives on average 1/p failure cycles -- 20/10/5/2.5
at assumed p of 0.05/0.10/0.20/0.40 -- and at an assumed
new-to-repair cost ratio of 10, annual cost in repair-cost
units rises from 50 at p = 0 to about 72.5/95/140/230:
the purchase stream, not the repair bill, owns the budget
once p grows.

Premissas assumidas por trás da tabela: 50 falhas por ano,
prazo médio de reparo de 30 dias, prazo de compra de unidade
nova de 180 dias. Uma unidade sobrevive em média 1/p ciclos
de falha -- 20/10/5/2,5 com p assumido de
0,05/0,10/0,20/0,40 -- e, com razão assumida de custo
novo/reparo de 10, o custo anual em unidades de custo de
reparo sobe de 50 com p = 0 para cerca de 72,5/95/140/230:
o fluxo de compra, não a conta de reparo, passa a mandar no
orçamento quando p cresce.

Stock frozen at the 9 units sized for assumed p of 0.05
holds the assumed 95% target only up to assumed p of about
0.064, with about 0.80 and 3.60 expected backorders at
assumed p of 0.20/0.40 against about 0.06 at design.
Without a funded purchase stream the pool itself drains:
losing an assumed 8 spares takes on average about
3.2/1.6/0.8 years at assumed p of 0.05/0.10/0.20 -- a
repairable fleet with no replacement budget is a countdown,
not a stock.

Estoque congelado nas 9 unidades dimensionadas para p
assumido de 0,05 segura a meta assumida de 95% só até p
assumido de cerca de 0,064, com cerca de 0,80 e 3,60 faltas
esperadas com p assumido de 0,20/0,40 contra cerca de 0,06
no projeto. Sem fluxo de compra financiado, o próprio
estoque drena: perder 8 sobressalentes assumidos leva em
média cerca de 3,2/1,6/0,8 anos com p assumido de
0,05/0,10/0,20 -- frota reparável sem orçamento de reposição
é contagem regressiva, não estoque.

Reading: condemnation is priced twice, in shelf and in
purchases. Consequences for the plan: every repairable-spare
claim states the measured condemnation fraction per part
class, the new-unit procurement lead against the repair
turnaround, the funded annual purchase stream over the
horizon, mean failure cycles per unit and the stock at the
measured p -- a repair contract that reports turnaround but
not condemnation hides both bills.

Leitura: a condenação é cobrada duas vezes, na prateleira e
nas compras. Consequências para o plano: toda afirmação de
sobressalente reparável declara a fração de condenação
medida por classe de peça, o prazo de compra da unidade nova
contra o de reparo, o fluxo anual de compra financiado no
horizonte, os ciclos médios de falha por unidade e o estoque
no p medido -- contrato de reparo que reporta prazo mas não
condenação esconde as duas contas.

## No-fault-found removals / Remoções sem defeito encontrado

Exact Poisson arithmetic under stated premises, not a claim
about any real part, bench or fleet. True failures are
assumed Poisson at an assumed fleet rate; an assumed
fraction f of all removals is no-fault-found (NFF): the unit
is pulled, a spare is fitted, the bench finds nothing and
the unit returns after an assumed shorter turnaround.
Removals per year are rate/(1-f), of which rate x f/(1-f)
are NFF, and units off the shelf are Poisson with assumed
mean mu = (rate x repair days + rate x f/(1-f) x NFF
days)/365. No value states any real NFF rate, turnaround,
bench load or requirement.

Aritmética exata de Poisson sob premissas declaradas, não
afirmação sobre peça, bancada ou frota reais. Falhas
verdadeiras são assumidas Poisson a uma taxa assumida da
frota; uma fração assumida f de todas as remoções é sem
defeito encontrado (NFF): a unidade é retirada, um
sobressalente é instalado, a bancada não encontra nada e a
unidade volta após prazo assumido mais curto. Remoções por
ano são taxa/(1-f), das quais taxa x f/(1-f) são NFF, e as
unidades fora da prateleira são Poisson com média assumida
mu = (taxa x dias de reparo + taxa x f/(1-f) x dias de
NFF)/365. Nenhum valor afirma taxa de NFF, prazo, carga de
bancada ou exigência reais.

| Assumed NFF fraction f / Fração assumida de NFF f | Removals per year / Remoções por ano | NFF removals per year / Remoções NFF por ano | Mean units in pipeline / Unidades médias no pipeline | Stock for assumed 95% / Estoque para 95% assumidos | Stock if NFF queues full repair turnaround / Estoque se NFF espera o prazo inteiro de reparo | Service of stock sized at assumed f = 0 / Serviço do estoque dimensionado a f assumido = 0 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 / 0 | 50 / 50 | 0 / 0 | about 4.11 / cerca de 4,11 | 8 units / 8 unidades | 8 units / 8 unidades | about 97.5% / cerca de 97,5% |
| 0.10 / 0,10 | about 55.6 / cerca de 55,6 | about 5.6 / cerca de 5,6 | about 4.26 / cerca de 4,26 | 8 units / 8 unidades | 8 units / 8 unidades | about 97.0% / cerca de 97,0% |
| 0.20 / 0,20 | 62.5 / 62,5 | 12.5 / 12,5 | about 4.45 / cerca de 4,45 | 8 units / 8 unidades | 9 units / 9 unidades | about 96.2% / cerca de 96,2% |
| 0.30 / 0,30 | about 71.4 / cerca de 71,4 | about 21.4 / cerca de 21,4 | about 4.70 / cerca de 4,70 | 9 units / 9 unidades | 10 units / 10 unidades | about 95.0% / cerca de 95,0% |
| 0.50 / 0,50 | 100 / 100 | 50 / 50 | about 5.48 / cerca de 5,48 | 10 units / 10 unidades | 13 units / 13 unidades | about 89.6% / cerca de 89,6% |
| 0.70 / 0,70 | about 166.7 / cerca de 166,7 | about 116.7 / cerca de 116,7 | about 7.31 / cerca de 7,31 | 12 units / 12 unidades | 20 units / 20 unidades | about 68.8% / cerca de 68,8% |

Assumed premises behind the table: 50 true failures a year,
30-day mean repair turnaround, 10-day NFF return. Fast
bench clearing softens the shelf -- stock frozen at the 8
units sized for assumed f = 0 holds the assumed 95% target
up to assumed f of about 0.30, with about 0.20 and 0.77
expected backorders at assumed f of 0.50/0.70 against about
0.04 at design -- but only if NFF units really return in
the assumed 10 days instead of queueing behind real
repairs, which at assumed f of 0.50 would need 13 spares,
not 10.

Premissas assumidas por trás da tabela: 50 falhas
verdadeiras por ano, prazo médio de reparo de 30 dias,
retorno de NFF em 10 dias. Liberação rápida na bancada
amortece a prateleira -- estoque congelado nas 8 unidades
dimensionadas para f assumido = 0 segura a meta assumida
de 95% até f assumido de cerca de 0,30, com cerca de 0,20
e 0,77 faltas esperadas com f assumido de 0,50/0,70 contra
cerca de 0,04 no projeto -- mas só se unidades NFF voltam
mesmo nos 10 dias assumidos em vez de esperar atrás dos
reparos reais, o que com f assumido de 0,50 pediria 13
sobressalentes, não 10.

The bench bill is not softened at all: at an assumed 2
bench-days per removal, load rises from 100 bench-days a
year at f = 0 to 125 at assumed f of 0.20, 200 at 0.50 and
about 333 at 0.70, spent mostly proving healthy units
healthy. Removals also masquerade as failures: apparent
MTBF estimated from removal logs is understated by the
factor (1-f) -- halved at assumed f of 0.50 -- so every
rate, stock and crew number downstream of a removal log
inherits the error.

A conta da bancada não é amortecida: com 2 dias de
bancada assumidos por remoção, a carga sobe de 100
dias de bancada por ano com f = 0 para 125 com f assumido
de 0,20, 200 com 0,50 e cerca de 333 com 0,70, gastos em
grande parte provando que unidade saudável é saudável.
Remoção também se disfarça de falha: o MTBF aparente
estimado de registros de remoção é subestimado pelo fator
(1-f) -- metade com f assumido de 0,50 --, logo toda taxa,
estoque e equipe a jusante de um registro de remoção
herda o erro.

Reading: a healthy unit pulled is not free -- it rents a
spare, occupies the bench and falsifies the failure rate.
Consequences for the plan: every repairable-spare and
repair-capacity claim states removals separately from true
failures, the measured no-fault-found fraction per part
class, the NFF return turnaround against the repair
turnaround, bench-days per removal and whether NFF units
queue behind real repairs; failure rates are estimated
from confirmed failures, never from removal counts alone.

Leitura: unidade saudável retirada não é grátis -- ela
aluga um sobressalente, ocupa a bancada e falsifica a taxa
de falha. Consequências para o plano: toda afirmação de
sobressalente reparável e de capacidade de reparo declara
remoções separadas de falhas verdadeiras, a fração medida
sem defeito encontrado por classe de peça, o prazo de
retorno de NFF contra o de reparo, dias de bancada por
remoção e se unidades NFF esperam atrás de reparos reais;
taxas de falha são estimadas de falhas confirmadas, nunca
só de contagens de remoção.

## Phantom inventory and recorded stock / Estoque fantasma e estoque registrado

Exact binomial/Poisson arithmetic under stated premises, not
a claim about any real store, record system or fleet. Demand
off the shelf is assumed Poisson with assumed mean mu = rate
x turnaround/365 (about 4.11 at an assumed 50 failures a
year and assumed 30-day turnaround), and each of an assumed
8 recorded units is independently actually present and
usable with assumed probability 1-q, so usable stock is
binomial and delivered service is its expectation over the
Poisson service curve. No value states any real phantom
rate, stock level or requirement.

Aritmética exata binomial/Poisson sob premissas declaradas,
não afirmação sobre almoxarifado, sistema de registro ou
frota reais. A demanda fora da prateleira é assumida Poisson
com média assumida mu = taxa x prazo/365 (cerca de 4,11 com
50 falhas por ano assumidas e prazo assumido de 30 dias), e
cada uma de 8 unidades registradas assumidas está de fato
presente e utilizável, independentemente, com probabilidade
assumida 1-q, logo o estoque utilizável é binomial e o
serviço entregue é sua esperança sobre a curva de serviço
de Poisson. Nenhum valor afirma taxa fantasma, nível de
estoque ou exigência reais.

| Assumed phantom fraction q / Fração fantasma assumida q | Expected usable units of 8 recorded / Unidades utilizáveis esperadas de 8 registradas | At least one phantom / Pelo menos uma fantasma | Delivered service / Serviço entregue | Expected backorders / Faltas esperadas | Recorded units for assumed 95% / Unidades registradas para 95% assumidos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 / 0 | 8.0 / 8,0 | 0% / 0% | about 97.5% / cerca de 97,5% | about 0.04 / cerca de 0,04 | 8 units / 8 unidades |
| 0.05 / 0,05 | 7.6 / 7,6 | about 33.7% / cerca de 33,7% | about 96.0% / cerca de 96,0% | about 0.07 / cerca de 0,07 | 8 units / 8 unidades |
| 0.10 / 0,10 | 7.2 / 7,2 | about 57.0% / cerca de 57,0% | about 93.9% / cerca de 93,9% | about 0.11 / cerca de 0,11 | 9 units / 9 unidades |
| 0.20 / 0,20 | 6.4 / 6,4 | about 83.2% / cerca de 83,2% | about 88.2% / cerca de 88,2% | about 0.22 / cerca de 0,22 | 10 units / 10 unidades |
| 0.30 / 0,30 | 5.6 / 5,6 | about 94.2% / cerca de 94,2% | about 80.2% / cerca de 80,2% | about 0.41 / cerca de 0,41 | 12 units / 12 unidades |
| 0.50 / 0,50 | 4.0 / 4,0 | about 99.6% / cerca de 99,6% | about 58.1% / cerca de 58,1% | about 1.03 / cerca de 1,03 | 17 units / 17 unidades |

Assumed premises behind the table: 50 failures a year,
30-day mean repair turnaround, 8 recorded units. The
assumed 95% target survives only up to assumed q of about
0.075 on the recorded 8: one phantom unit in thirteen
spends the whole margin the eighth unit bought, and at
assumed q of 0.10 the shelf already delivers about 93.9%
while the record still reads 8. Buying recorded units back
to the target takes 8/9/10/12/17 recorded units at assumed
q of 0.05/0.10/0.20/0.30/0.50 -- at q of 0.50 more than
double the shelf is bought to stand still, and the phantom
half still falsifies every reorder point, audit and rate
computed from the record.

Premissas assumidas por trás da tabela: 50 falhas por ano,
prazo médio de reparo de 30 dias, 8 unidades registradas.
A meta assumida de 95% sobrevive só até q assumido de cerca
de 0,075 nas 8 registradas: uma unidade fantasma em treze
gasta toda a margem que a oitava unidade comprou, e com q
assumido de 0,10 a prateleira já entrega cerca de 93,9%
enquanto o registro continua lendo 8. Comprar unidades
registradas de volta à meta pede 8/9/10/12/17 unidades
registradas com q assumido de 0,05/0,10/0,20/0,30/0,50 --
com q de 0,50 compra-se mais que o dobro da prateleira
para ficar no mesmo lugar, e a metade fantasma segue
falsificando todo ponto de reposição, auditoria e taxa
calculados do registro.

Counting is the cheaper instrument but a weak one at small
scale: checking all 8 recorded units detects at least one
phantom with probability only about 33.7% at assumed q of
0.05 and 57.0% at 0.10, so a clean count of a small shelf
is weak evidence of clean records; assumed counts of 20/50
recorded units detect about 64.2%/92.3% at q of 0.05 and
about 87.8%/99.5% at q of 0.10. Accuracy of the record is
therefore a measured quantity with a sample size, not a
property a small clean count can certify.

Contar é o instrumento mais barato, mas fraco em escala
pequena: conferir as 8 unidades registradas detecta pelo
menos uma fantasma com probabilidade de só cerca de 33,7%
com q assumido de 0,05 e 57,0% com 0,10, logo contagem
limpa de prateleira pequena é evidência fraca de registro
limpo; contagens assumidas de 20/50 unidades registradas
detectam cerca de 64,2%/92,3% com q de 0,05 e cerca de
87,8%/99,5% com q de 0,10. A exatidão do registro é,
portanto, quantidade medida com tamanho de amostra, não
propriedade que uma contagem pequena e limpa possa
certificar.

Reading: the shelf that serves is the usable shelf, not the
recorded one. Consequences for the plan: every spare-stock
claim states recorded stock, the measured phantom fraction
per part class and store, expected usable stock, count size
and interval, and service computed on usable stock; buying
recorded units is never presented as repairing record
accuracy, and a clean small count is never presented as
proof of clean records.

Leitura: a prateleira que serve é a utilizável, não a
registrada. Consequências para o plano: toda afirmação de
estoque de sobressalentes declara estoque registrado, a
fração fantasma medida por classe de peça e almoxarifado,
estoque utilizável esperado, tamanho e intervalo da
contagem e serviço calculado sobre o estoque utilizável;
comprar unidades registradas nunca é apresentado como
conserto da exatidão do registro, e contagem pequena e
limpa nunca é apresentada como prova de registro limpo.

## Cannibalization and donor holes / Canibalização e buracos doadores

Exact arithmetic under stated premises, not a claim about
any real fleet: a failed critical site waits an assumed
30-day repair, or takes a working unit from an assumed
donor site, returns in an assumed 1 transfer day, and the
donor stays down the full assumed 30 days until the
repaired unit comes back.

Aritmética exata sob premissas assumidas, sem afirmar
nada sobre frota real: um sítio crítico falhado espera um
reparo assumido de 30 dias, ou toma uma unidade operante
de um sítio doador assumido, volta em 1 dia assumido de
transferência, e o doador fica parado os 30 dias assumidos
inteiros até a unidade reparada voltar.

| Assumed priority weight / Peso de prioridade assumido | Weighted site-days waiting / Sítio-dias ponderados esperando | Weighted site-days cannibalized / Sítio-dias ponderados canibalizando | Weighted reduction / Redução ponderada |
|---:|---:|---:|---:|
| 1 | 30 | 31 | about -3.3% / cerca de -3,3% |
| 2 | 60 | 32 | about 46.7% / cerca de 46,7% |
| 5 | 150 | 35 | about 76.7% / cerca de 76,7% |
| 10 | 300 | 40 | about 86.7% / cerca de 86,7% |
| 20 | 600 | 50 | about 91.7% / cerca de 91,7% |

Unweighted, cannibalization loses 31 site-days against 30
for waiting: the transfer day is paid twice, once by each
site, so at equal priority it is about 3.3% worse than
doing nothing. It pays only as priority weighting --
break-even needs the critical site worth about 1.034
donors at an assumed 1-day transfer, about 1.304 at 7
days and 1.875 at 14 -- and every weighted gain is bought
by moving the hole, not closing it. The hole stays
exposed: with an assumed 20 sites failing an assumed 0.5
times a site-year, at least one of the other 19 fails
during the assumed 30-day donor hole with probability
about 54.2% (about 32.3% at 0.25, 79.0% at 1.0), inviting
a second donor and a chain. At an assumed 2.5
cannibalizations a year the fleet carries a mean of about
0.205 donor holes, runs at least one site short about
18.6% of the time and books 75 donor site-days a year
that critical-site availability never shows.

Sem ponderação, canibalizar perde 31 sítio-dias contra 30
esperando: o dia de transferência é pago duas vezes, uma
por cada sítio, logo com prioridade igual é cerca de 3,3%
pior que não fazer nada. Só paga como ponderação de
prioridade -- o equilíbrio pede o sítio crítico valendo
cerca de 1,034 doadores com transferência assumida de 1
dia, cerca de 1,304 com 7 dias e 1,875 com 14 -- e todo
ganho ponderado é comprado movendo o buraco, não
fechando-o. O buraco segue exposto: com 20 sítios
assumidos falhando 0,5 vez assumida por sítio-ano, pelo
menos um dos outros 19 falha durante o buraco doador
assumido de 30 dias com probabilidade de cerca de 54,2%
(cerca de 32,3% com 0,25, 79,0% com 1,0), convidando um
segundo doador e uma cadeia. Com 2,5 canibalizações
assumidas por ano, a frota carrega média de cerca de
0,205 buracos doadores, opera com pelo menos um sítio a
menos cerca de 18,6% do tempo e registra 75 sítio-dias
doadores por ano que a disponibilidade do sítio crítico
nunca mostra.

Reading: cannibalization is a priority instrument, not a
spare. Consequences for the plan: every cannibalization
declares the priority weights that justify it, transfer
time, the donor hole with its restoration date and owner,
donor site-days in fleet availability (never only
critical-site availability), and a chain limit -- how many
simultaneous donor holes are allowed before the practice
stops and the shortage is declared as shortage.

Leitura: canibalização é instrumento de prioridade, não
sobressalente. Consequências para o plano: toda
canibalização declara os pesos de prioridade que a
justificam, tempo de transferência, o buraco doador com
data e responsável pela restauração, sítio-dias doadores
na disponibilidade da frota (nunca só na do sítio
crítico) e um limite de cadeia -- quantos buracos
doadores simultâneos são permitidos antes de a prática
parar e a escassez ser declarada como escassez.

## Maintenance-induced failures / Falhas induzidas pela manutenção

Exact geometric arithmetic under stated premises, not a
claim about any real crew or fleet: each intervention is
assumed to induce a further failure with probability p,
independently, and that failure's repair can induce
another, so total events multiply by 1/(1-p). The assumed
baseline is 50 original failures a year at an assumed 3
downtime days each, 150 site-days.

Aritmética geométrica exata sob premissas assumidas, sem
afirmar nada sobre equipe ou frota reais: cada intervenção
induz outra falha com probabilidade p assumida, de forma
independente, e o reparo dessa falha pode induzir outra,
logo os eventos totais multiplicam por 1/(1-p). A base
assumida é de 50 falhas originais por ano a 3 dias
assumidos de parada cada, 150 sítio-dias.

| Assumed induced probability p / Probabilidade induzida assumida p | Event multiplier / Multiplicador de eventos | Site-days per year / Sítio-dias por ano | Extra site-days / Sítio-dias extras | Probability of at least one induced / Probabilidade de pelo menos uma induzida |
|---:|---:|---:|---:|---:|
| 0 | 1.000 / 1,000 | 150.0 / 150,0 | 0.0 / 0,0 | 0% |
| 0.01 / 0,01 | about 1.010 / cerca de 1,010 | about 151.5 / cerca de 151,5 | about 1.5 / cerca de 1,5 | about 39.5% / cerca de 39,5% |
| 0.02 / 0,02 | about 1.020 / cerca de 1,020 | about 153.1 / cerca de 153,1 | about 3.1 / cerca de 3,1 | about 63.6% / cerca de 63,6% |
| 0.05 / 0,05 | about 1.053 / cerca de 1,053 | about 157.9 / cerca de 157,9 | about 7.9 / cerca de 7,9 | about 92.3% / cerca de 92,3% |
| 0.10 / 0,10 | about 1.111 / cerca de 1,111 | about 166.7 / cerca de 166,7 | about 16.7 / cerca de 16,7 | about 99.5% / cerca de 99,5% |
| 0.20 / 0,20 | 1.250 / 1,250 | 187.5 / 187,5 | 37.5 / 37,5 | about 100% / cerca de 100% |

The equipment is blamed for the multiplier: the apparent
failure rate inflates by 1/(1-p) and the apparent MTBF
shortens by the fraction p, so reliability statistics that
do not separate induced failures punish the hardware for
the intervention. Scale makes even a small p a certainty
somewhere -- at least one induced failure among the
assumed 50 originals has probability about 63.6% at p
0.02 assumed and about 92.3% at 0.05 -- so "it never
happens here" is not evidence that p is zero. Independent
verification is not free either: adding an assumed 0.25
day to every intervention and optimistically catching an
assumed 90% of induced failures inside that window only
pays above p of about 8.5% assumed (about 3.6% if
verification costs an assumed 0.1 day, about 27.0% at an
assumed 1 day); below that, verifying everything costs
more downtime than the induced failures it prevents.
Halving p from 0.10 to 0.05 assumed saves about 8.77
site-days a year in this arithmetic, from 0.20 to 0.10
about 20.83.

O equipamento é culpado pelo multiplicador: a taxa
aparente de falha infla por 1/(1-p) e o MTBF aparente
encurta pela fração p, logo estatísticas de confiabilidade
que não separam falhas induzidas punem o hardware pela
intervenção. A escala torna até um p pequeno certeza em
algum lugar -- pelo menos uma falha induzida entre as 50
originais assumidas tem probabilidade de cerca de 63,6%
com p assumido de 0,02 e cerca de 92,3% com 0,05 --, logo
"isso nunca acontece aqui" não é evidência de que p seja
zero. Verificação independente também não é grátis:
somar 0,25 dia assumido a cada intervenção e, de forma
otimista, capturar 90% assumidos das falhas induzidas
nessa janela só paga acima de p assumido de cerca de 8,5%
(cerca de 3,6% se a verificação custar 0,1 dia assumido,
cerca de 27,0% com 1 dia assumido); abaixo disso,
verificar tudo custa mais parada que as falhas induzidas
que evita. Reduzir p à metade, de 0,10 para 0,05
assumidos, economiza cerca de 8,77 sítio-dias por ano
nesta aritmética; de 0,20 para 0,10, cerca de 20,83.

Reading: maintenance is part of the failure process, not
outside it. Consequences for the plan: induced failures
are recorded as their own category, separated from
equipment failures in every rate and MTBF; the induced
probability is estimated per intervention class from
return-visit data; independent verification is targeted
where p or consequence is highest, with its time cost
declared against the break-even; and no reliability claim
is accepted from statistics that cannot say how many of
the failures the maintenance itself caused.

Leitura: a manutenção faz parte do processo de falha, não
está fora dele. Consequências para o plano: falhas
induzidas são registradas como categoria própria, separadas
das falhas de equipamento em toda taxa e MTBF; a
probabilidade induzida é estimada por classe de
intervenção a partir dos dados de revisita; a verificação
independente é direcionada a onde p ou a consequência é
maior, com seu custo de tempo declarado contra o ponto de
equilíbrio; e nenhuma afirmação de confiabilidade é aceita
de estatísticas que não sabem dizer quantas falhas a
própria manutenção causou.

## Deferred-maintenance backlog / Backlog de manutenção diferida

Exact fluid arithmetic under stated premises, not a claim
about any real fleet or budget: jobs arrive at an assumed
rate, crews complete an assumed capacity, and the backlog
moves by arrivals minus capacity every year. The assumed
baseline is an initial backlog of 10 jobs and 50 jobs
arriving a year.

Aritmética fluida exata sob premissas assumidas, sem afirmar
nada sobre frota ou orçamento reais: serviços chegam a uma
taxa assumida, equipes concluem uma capacidade assumida e o
backlog se move por chegadas menos capacidade a cada ano. A
base assumida é backlog inicial de 10 serviços e 50 serviços
chegando por ano.

| Assumed capacity (jobs/year) / Capacidade assumida (serviços/ano) | Backlog after 1/3/5 assumed years / Backlog após 1/3/5 anos assumidos | Wait joining after 5 years / Espera de quem entra após 5 anos | Years to clear initial backlog / Anos para limpar o backlog inicial |
|---:|---:|---:|---:|
| 40 | 20 / 40 / 60 | about 548 days / cerca de 548 dias | never / nunca |
| 45 | 15 / 25 / 35 | about 284 days / cerca de 284 dias | never / nunca |
| 48 | 12 / 16 / 20 | about 152 days / cerca de 152 dias | never / nunca |
| 50 | 10 / 10 / 10 | 73 days / 73 dias | never / nunca |
| 55 | 5 / 0 / 0 | 0 days / 0 dias | 2 |
| 60 | 0 / 0 / 0 | 0 days / 0 dias | 1 |

Capacity exactly equal to arrivals is not recovery: the
assumed 10-job backlog and its about 73-day wait become
permanent, and a budget that funds only arrivals funds a
permanent backlog. Only surplus capacity clears, in
backlog-over-surplus years: clearing the assumed initial
backlog in an assumed 1/2/5 years requires an assumed
60/55/52 jobs a year, so the catch-up bill is arrivals plus
backlog over the chosen horizon, never arrivals alone.
Postponing the surge compounds it: after an assumed 5 years
at an assumed capacity of 45 jobs a year, an assumed surge
capacity of 65 needs about 2.33 years just to return to
zero, while the oldest jobs have already waited years. And
deferral can raise the job itself: at an assumed cost
growth of 20% per year deferred, a job done 1/2/3/5 assumed
years late costs about 1.20/1.44/1.73/2.49 times the
on-time job, so the backlog compounds in money as well as
in count.

Capacidade exatamente igual às chegadas não é recuperação:
o backlog assumido de 10 serviços e sua espera de cerca de
73 dias viram permanentes, e orçamento que financia só as
chegadas financia um backlog permanente. Só a capacidade
excedente limpa, em backlog sobre excedente anos: limpar o
backlog inicial assumido em 1/2/5 anos assumidos exige
60/55/52 serviços assumidos por ano, logo a conta da
recuperação é chegadas mais backlog sobre o horizonte
escolhido, nunca só as chegadas. Adiar o mutirão compõe o
problema: após 5 anos assumidos a capacidade assumida de
45 serviços por ano, capacidade de mutirão assumida de 65
precisa de cerca de 2,33 anos só para voltar a zero,
enquanto os serviços mais antigos já esperaram anos. E o
diferimento pode encarecer o próprio serviço: com
crescimento de custo assumido de 20% por ano diferido, um
serviço feito 1/2/3/5 anos assumidos atrasado custa cerca
de 1,20/1,44/1,73/2,49 vezes o serviço no prazo, logo o
backlog compõe em dinheiro além de em contagem.

Reading: deferred maintenance is a queue with an age, not a
savings account. Consequences for the plan: every
maintenance plan states arrivals, capacity, backlog count
and age distribution, the wait a new job faces, the surplus
and horizon that clear the backlog, and the cost growth of
deferral per job class; capacity at or below arrivals is
declared as a permanent or growing backlog, never as
recovery; and no availability claim is accepted from a plan
that cannot say how old its oldest deferred job is.

Leitura: manutenção diferida é fila com idade, não conta
poupança. Consequências para o plano: todo plano de
manutenção declara chegadas, capacidade, contagem e
distribuição de idade do backlog, a espera que um serviço
novo enfrenta, o excedente e o horizonte que limpam o
backlog e o crescimento de custo do diferimento por classe
de serviço; capacidade igual ou abaixo das chegadas é
declarada como backlog permanente ou crescente, nunca como
recuperação; e nenhuma afirmação de disponibilidade é
aceita de um plano que não sabe dizer a idade do seu
serviço diferido mais antigo.

## Crew turnover and training / Rotatividade e treinamento de equipes

Exact steady-state arithmetic under stated premises, not a
claim about any real crew: each assumed departure costs
0.85 full-time-equivalent years before the replacement is
whole -- an assumed 0.25-year vacancy at zero, an assumed
training year at an assumed 50% productivity, and an
assumed 10% mentor load over that year. The assumed crew
is 20 heads.

Aritmética exata de regime estacionário sob premissas
assumidas, sem afirmar nada sobre equipe real: cada saída
assumida custa 0,85 ano-equivalente de tempo integral
antes de a reposição estar inteira -- vacância assumida
de 0,25 ano a zero, ano assumido de treinamento a
produtividade assumida de 50% e carga assumida de mentor
de 10% nesse ano. A equipe assumida é de 20 pessoas.

| Assumed annual turnover / Rotatividade anual assumida | Effective FTE lost / Equivalentes efetivos perdidos | Capacity loss / Perda de capacidade | Headcount for 20 effective / Quadro para 20 efetivos | Share under two years / Parcela com menos de dois anos | Median tenure / Tempo mediano no posto |
|---:|---:|---:|---:|---:|---:|
| 5% | about 0.85 / cerca de 0,85 | about 4.25% / cerca de 4,25% | about 20.89 / cerca de 20,89 | about 9.75% / cerca de 9,75% | about 13.5 years / cerca de 13,5 anos |
| 10% | about 1.70 / cerca de 1,70 | about 8.5% / cerca de 8,5% | about 21.86 / cerca de 21,86 | about 19% / cerca de 19% | about 6.58 years / cerca de 6,58 anos |
| 20% | about 3.40 / cerca de 3,40 | about 17.0% / cerca de 17,0% | about 24.10 / cerca de 24,10 | about 36% / cerca de 36% | about 3.11 years / cerca de 3,11 anos |
| 30% | about 5.10 / cerca de 5,10 | about 25.5% / cerca de 25,5% | about 26.85 / cerca de 26,85 | about 51% / cerca de 51% | about 1.94 years / cerca de 1,94 anos |

A roster funded at exactly the nominal requirement is a
capacity shortfall: at 20% assumed turnover the assumed
20-head crew delivers about 16.6 effective FTE, with
about 4 trainees in the pipeline at any time. Experience
moves with the count: a randomly paired two-person crew
is both-under-two-years about 0.95/3.61/12.96/26.01% of
the time at assumed turnover of 5/10/20/30%. Keeping
capacity loss at or below an assumed 5% caps turnover at
about 5.88% a year under these premises, and an assumed
10% loss at about 11.76%; shortening training or vacancy
moves that ceiling, hiring faster alone does not, because
every replacement re-pays the ramp.

Quadro financiado exatamente na necessidade nominal é
déficit de capacidade: a 20% assumidos de rotatividade,
a equipe assumida de 20 cabeças entrega cerca de 16,6
equivalentes efetivos, com cerca de 4 pessoas em
treinamento no fluxo a qualquer momento. A experiência
se move com a contagem: dupla sorteada é
ambas-com-menos-de-dois-anos cerca de
0,95/3,61/12,96/26,01% das vezes com rotatividade
assumida de 5/10/20/30%. Manter a perda de capacidade
em no máximo 5% assumidos limita a rotatividade a cerca
de 5,88% ao ano sob essas premissas, e perda assumida
de 10% a cerca de 11,76%; encurtar treinamento ou
vacância move esse teto, contratar mais rápido sozinho
não, porque cada reposição repaga a rampa.

Reading: headcount is not capacity while replacements
ramp up. Consequences for the plan: every staffing plan
states turnover, vacancy, training time and productivity,
mentor load, effective FTE against nominal headcount,
trainees in the pipeline and experience mix by role
class; a roster equal to the requirement is declared as
a capacity shortfall, never as full strength; and no
availability claim is accepted from a plan that counts
trainees and mentors as whole technicians.

Leitura: quadro nominal não é capacidade enquanto as
reposições sobem a rampa. Consequências para o plano:
todo plano de pessoal declara rotatividade, vacância,
tempo e produtividade de treinamento, carga de mentor,
equivalentes efetivos contra quadro nominal, pessoas em
treinamento no fluxo e mistura de experiência por classe
de função; quadro igual à necessidade é declarado como
déficit de capacidade, nunca como força completa; e
nenhuma afirmação de disponibilidade é aceita de plano
que conta quem treina e quem mentora como técnicos
inteiros.

## Shift coverage / Cobertura de turno

Exact arithmetic under stated premises, not a claim about
any real roster, contract or labour rule: an assumed post
staffed without interruption needs an assumed 8,760 hours
a year, and an assumed worker contracted for an assumed
40 hours a week over an assumed 52 weeks offers an
assumed 2,080 nominal hours.

Aritmética exata sob premissas assumidas, sem afirmar
nada sobre quadro, contrato ou regra trabalhista reais:
posto assumido ocupado sem interrupção pede 8.760 horas
assumidas por ano, e pessoa assumida contratada por 40
horas assumidas por semana em 52 semanas assumidas
oferece 2.080 horas nominais assumidas.

| Assumed unavailable fraction / Fração indisponível assumida | Workers required per post / Pessoas exigidas por posto | Four-head roster coverage / Cobertura com quadro de quatro | Uncovered hours a year, four heads / Horas descobertas por ano, quatro cabeças | Uncovered hours a year, five heads / Horas descobertas por ano, cinco cabeças |
|---:|---:|---:|---:|---:|
| 0% | about 4.21 / cerca de 4,21 | about 95.0% / cerca de 95,0% | about 440 / cerca de 440 | 0 |
| 10% | about 4.68 / cerca de 4,68 | about 85.5% / cerca de 85,5% | about 1,272 / cerca de 1.272 | 0 |
| 20% | about 5.26 / cerca de 5,26 | about 76.0% / cerca de 76,0% | about 2,104 / cerca de 2.104 | about 440 / cerca de 440 |
| 30% | about 6.02 / cerca de 6,02 | about 66.5% / cerca de 66,5% | about 2,936 / cerca de 2.936 | about 1,480 / cerca de 1.480 |

Inverted, a roster of five assumed heads tolerates at
most about 15.77% assumed unavailability before the post
goes uncovered, six about 29.81%, and four tolerates
none at all -- it is short even if nobody is ever absent.
The hours are also not office hours: against an assumed
40-hour office week, about 76.19% of a continuous post
(about 6,674 assumed hours a year) falls outside it, so a
plan staffed only in office hours is a plan for about
23.81% of the year.

Invertendo, quadro de cinco cabeças assumidas tolera no
máximo cerca de 15,77% de indisponibilidade assumida
antes de o posto ficar descoberto, seis toleram cerca de
29,81% e quatro não toleram nenhuma -- falta gente mesmo
se ninguém faltar nunca. As horas também não são de
expediente: contra semana de expediente assumida de 40
horas, cerca de 76,19% de um posto contínuo (cerca de
6.674 horas assumidas por ano) cai fora dela, logo plano
com gente só no expediente é plano para cerca de 23,81%
do ano.

Reading: one continuous post is not one person, or four.
Consequences for the plan: every operations plan states
continuous posts, hours per post, nominal hours,
unavailable fraction, workers required per post, roster
against requirement, uncovered hours and out-of-office
share by post class; a roster below the requirement is
declared as uncovered hours, never as full coverage; and
no availability claim is accepted from a plan that staffs
a continuous post with a headcount that cannot cover its
hours.

Leitura: um posto contínuo não é uma pessoa, nem quatro.
Consequências para o plano: todo plano de operação
declara postos contínuos, horas por posto, horas
nominais, fração indisponível, pessoas exigidas por
posto, quadro contra exigência, horas descobertas e
parcela fora do expediente por classe de posto; quadro
abaixo da exigência é declarado como horas descobertas,
nunca como cobertura integral; e nenhuma afirmação de
disponibilidade é aceita de plano que ocupa posto
contínuo com quadro que não cobre as horas dele.

## On-call escalation / Escalação de plantão

Exact arithmetic under stated premises, not a claim about
any real roster or person: if each assumed responder
acknowledges within an assumed window with assumed
probability p, independently, a sequential chain of k
assumed responders leaves nobody acknowledging with
probability (1-p)^k.

Aritmética exata sob premissas assumidas, sem afirmar
nada sobre quadro ou pessoa reais: se cada pessoa
assumida de plantão confirma recebimento dentro de
janela assumida com probabilidade assumida p, de forma
independente, cadeia sequencial de k pessoas assumidas
deixa ninguém confirmando com probabilidade (1-p)^k.

| Assumed ack probability / Probabilidade assumida de confirmação | Chain of 1 / Cadeia de 1 | Chain of 2 / Cadeia de 2 | Chain of 3 / Cadeia de 3 | Chain of 4 / Cadeia de 4 |
|---:|---:|---:|---:|---:|
| 0.7 | about 30% / cerca de 30% | about 9% / cerca de 9% | about 2.7% / cerca de 2,7% | about 0.81% / cerca de 0,81% |
| 0.8 | about 20% / cerca de 20% | about 4% / cerca de 4% | about 0.8% / cerca de 0,8% | about 0.16% / cerca de 0,16% |
| 0.9 | about 10% / cerca de 10% | about 1% / cerca de 1% | about 0.1% / cerca de 0,1% | about 0.01% / cerca de 0,01% |

Against an assumed 50 incidents a year, one assumed
responder at assumed p of 0.8 means about 10 incidents a
year nobody acknowledges, three mean about 0.4.
Reaching an assumed no-acknowledgement probability of
0.1% needs an assumed chain of 6/5/3 responders at
assumed p of 0.7/0.8/0.9. Depth is bought with time:
with an assumed 15-minute window per step, the worst
case before the chain is exhausted is 15/30/45/60
assumed minutes for a chain of 1/2/3/4, so a deadline
shorter than the chain's windows cannot use the whole
chain. Independence is the fragile premise: if an
assumed common fraction c of incidents makes every
responder unavailable at once (same night, same dead
coverage, same event), the no-acknowledgement
probability is c + (1-c)(1-p)^k and never falls below
c -- at assumed p of 0.8 and assumed c of 5%,
lengthening the chain from two to six assumed
responders moves it only from about 8.8% to about
5.01%, against about 0.0064% under independence.

Contra 50 incidentes assumidos por ano, uma pessoa
assumida de plantão com p assumido de 0,8 significa
cerca de 10 incidentes por ano que ninguém confirma,
três significam cerca de 0,4. Chegar a probabilidade
assumida de não confirmação de 0,1% pede cadeia
assumida de 6/5/3 pessoas com p assumido de
0,7/0,8/0,9. Profundidade se compra com tempo: com
janela assumida de 15 minutos por passo, o pior caso
antes de esgotar a cadeia é de 15/30/45/60 minutos
assumidos para cadeia de 1/2/3/4, logo prazo menor
que as janelas da cadeia não usa a cadeia inteira.
Independência é a premissa frágil: se fração comum
assumida c dos incidentes torna todas as pessoas
indisponíveis ao mesmo tempo (mesma noite, mesma
cobertura morta, mesmo evento), a probabilidade de
não confirmação é c + (1-c)(1-p)^k e nunca cai abaixo
de c -- com p assumido de 0,8 e c assumido de 5%,
alongar a cadeia de duas para seis pessoas assumidas
move só de cerca de 8,8% para cerca de 5,01%, contra
cerca de 0,0064% sob independência.

Reading: an on-call name is not an acknowledgement.
Consequences for the plan: every operations plan
states acknowledgement probability per responder class
and time of day, chain length and order, window per
step, worst-case time to exhaust the chain,
no-acknowledgement probability and expected
unacknowledged incidents a year, and the common
unavailability fraction with its floor; a single named
responder is declared with its unacknowledged share,
never as coverage; and no availability claim is
accepted from an escalation chain whose common-mode
floor already exceeds its target.

Leitura: nome de plantão não é confirmação.
Consequências para o plano: todo plano de operação
declara probabilidade de confirmação por classe de
pessoa e horário, tamanho e ordem da cadeia, janela
por passo, pior tempo para esgotar a cadeia,
probabilidade de não confirmação e incidentes não
confirmados esperados por ano, e a fração comum de
indisponibilidade com seu piso; pessoa única nomeada
é declarada com sua parcela não confirmada, nunca
como cobertura; e nenhuma afirmação de
disponibilidade é aceita de cadeia de escalação cujo
piso de causa comum já passa da meta.

## Simultaneous incidents / Incidentes simultâneos

Exact Erlang B (loss-system) arithmetic under stated
premises, not a claim about any real incident rate or
roster: assumed incidents arrive as a Poisson stream at
an assumed rate per day, each occupies one assumed
responder for an assumed mean handling time of 4 hours,
the offered load is a = rate x 4 / 24 erlangs, and an
incident that finds every assumed responder busy is
blocked, waiting unhandled -- there is no queue in this
model, unlike the repair-crew queue. The table is the
blocking probability.

Aritmética exata de Erlang B (sistema de perda) sob
premissas assumidas, sem afirmar nada sobre taxa de
incidentes ou quadro reais: incidentes assumidos chegam
como fluxo de Poisson a taxa assumida por dia, cada um
ocupa uma pessoa assumida por tempo médio assumido de
atendimento de 4 horas, a carga oferecida é
a = taxa x 4 / 24 erlangs, e incidente que encontra
todas as pessoas assumidas ocupadas fica bloqueado,
esperando sem atendimento -- neste modelo não há fila,
diferente da fila de equipes de reparo. A tabela é a
probabilidade de bloqueio.

| Assumed rate (4 h handling) / Taxa assumida (atendimento de 4 h) | 1 responder / 1 pessoa | 2 responders / 2 pessoas | 3 responders / 3 pessoas | 4 responders / 4 pessoas |
|---|---:|---:|---:|---:|
| assumed 0.5/day / 0,5/dia assumido | about 7.69% / cerca de 7,69% | about 0.319% / cerca de 0,319% | about 0.0089% / cerca de 0,0089% | about 0.00018% / cerca de 0,00018% |
| assumed 1/day / 1/dia assumido | about 14.3% / cerca de 14,3% | about 1.18% / cerca de 1,18% | about 0.0653% / cerca de 0,0653% | about 0.0027% / cerca de 0,0027% |
| assumed 2/day / 2/dia assumidos | about 25% / cerca de 25% | about 4% / cerca de 4% | about 0.442% / cerca de 0,442% | about 0.0369% / cerca de 0,0369% |
| assumed surge x5 / surto x5 assumido | about 45.5% / cerca de 45,5% | about 15.9% / cerca de 15,9% | about 4.24% / cerca de 4,24% | about 0.875% / cerca de 0,875% |
| assumed surge x10 / surto x10 assumido | about 62.5% / cerca de 62,5% | about 34.2% / cerca de 34,2% | about 16% / cerca de 16% | about 6.24% / cerca de 6,24% |
| assumed surge x20 / surto x20 assumido | about 76.9% / cerca de 76,9% | about 56.2% / cerca de 56,2% | about 38.4% / cerca de 38,4% | about 24.3% / cerca de 24,3% |

At an assumed 1 incident a day, a is about 0.167 -- one
assumed responder looks only about 16.7% busy on
average -- yet about 14.3% of arriving incidents find
that sole responder busy, about 52 blocked a year,
because arrivals sample busy moments, not the average.
Two assumed responders still block about 1.18% (about
4.3 a year) and three about 0.065%, so assumed blocking
of at most 1% already needs three assumed responders at
the base rate. Doubling assumed handling to 8 hours is
exactly doubling the assumed rate in this arithmetic
(a about 0.333, one responder blocks 25%, two 4%).
Surge is where the roster breaks: an assumed rate
multiplier of 5/10/20 times (storm, flood, shared
failure) takes a to about 0.83/1.67/3.33, two assumed
responders block about 15.9/34.2/56.2% and even four
block about 0.88/6.24/24.3%; holding blocking at or
below an assumed 1% needs 4/6/9 assumed responders
under those assumed surges, and at or below an assumed
0.1% needs 6/8/11. Correlated arrivals break the
Poisson premise and make blocking worse, so these
numbers are floors.

Com 1 incidente assumido por dia, a é cerca de 0,167 --
uma pessoa assumida parece só cerca de 16,7% ocupada
em média --, mas cerca de 14,3% dos incidentes que
chegam encontram essa pessoa única ocupada, cerca de
52 bloqueados por ano, porque chegadas amostram os
momentos ocupados, não a média. Duas pessoas assumidas
ainda bloqueiam cerca de 1,18% (cerca de 4,3 por ano)
e três cerca de 0,065%, logo bloqueio assumido de no
máximo 1% já pede três pessoas assumidas na taxa base.
Dobrar o atendimento assumido para 8 horas é exatamente
dobrar a taxa assumida nesta aritmética (a cerca de
0,333, uma pessoa bloqueia 25%, duas 4%). O surto é
onde o quadro quebra: multiplicador assumido de taxa
de 5/10/20 vezes (tempestade, enchente, falha
compartilhada) leva a a cerca de 0,83/1,67/3,33, duas
pessoas assumidas bloqueiam cerca de 15,9/34,2/56,2%
e até quatro bloqueiam cerca de 0,88/6,24/24,3%;
segurar bloqueio em no máximo 1% assumido pede 4/6/9
pessoas assumidas nesses surtos assumidos, e em no
máximo 0,1% assumido pede 6/8/11. Chegadas
correlacionadas quebram a premissa de Poisson e pioram
o bloqueio, logo estes números são pisos.

Reading: low average occupancy is not a free responder.
Consequences for the plan: every operations plan states
incident rate, handling time, offered load, simultaneous
responders available, blocking probability and expected
blocked incidents at the base rate and under a declared
surge, with surge reinforcement or declared degradation;
a roster sized by average occupancy is declared as
blocking, never as coverage; and no availability claim
is accepted from a roster whose surge blocking already
exceeds its target.

Leitura: ocupação média baixa não é pessoa livre.
Consequências para o plano: todo plano de operação
declara taxa de incidentes, tempo de atendimento, carga
oferecida, pessoas simultâneas disponíveis,
probabilidade de bloqueio e incidentes bloqueados
esperados na taxa base e em surto declarado, com
reforço ou degradação declarada para o surto; quadro
dimensionado pela ocupação média é declarado como
bloqueio, nunca como cobertura; e nenhuma afirmação de
disponibilidade é aceita de quadro cujo bloqueio em
surto já passa da meta.

## Incident priority / Prioridade de incidentes

Exact nonpreemptive-priority M/G/1 arithmetic (Cobham)
under stated premises, not a claim about any real
incident rate, handling time or triage rule: one assumed
responder, assumed incidents arriving as a Poisson
stream, exponential handling with an assumed mean of
4 hours. The assumed high class jumps the queue but
cannot interrupt the job in progress. Mean queue waits
are W_high = W0/(1-rho_high) and
W_low = W0/((1-rho_high)(1-rho_total)), where W0 is the
residual-service term, against W0/(1-rho_total) with no
priority at all. The table is mean queue wait in hours.

Aritmética exata de prioridade não preemptiva M/G/1
(Cobham) sob premissas assumidas, sem afirmar nada sobre
taxa de incidentes, tempo de atendimento ou regra de
triagem reais: uma pessoa assumida, incidentes assumidos
em fluxo de Poisson, atendimento exponencial com média
assumida de 4 horas. A classe alta assumida fura a fila
mas não interrompe o atendimento em curso. As esperas
médias em fila são W_alta = W0/(1-rho_alta) e
W_baixa = W0/((1-rho_alta)(1-rho_total)), com W0 o termo
de serviço residual, contra W0/(1-rho_total) sem
prioridade alguma. A tabela é a espera média em fila em
horas.

| Assumed rate/day / Taxa assumida/dia | Utilization / Utilização | FCFS wait / Espera por chegada | Residual floor / Piso residual | High 10% / Alta 10% | Low 10% / Baixa 10% | High 50% / Alta 50% | Low 50% / Baixa 50% |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.333 | 2.00 | 1.33 | 1.38 | 2.07 | 1.60 | 2.40 |
| 4 | 0.667 | 8.00 | 2.67 | 2.86 | 8.57 | 4.00 | 12.00 |
| 5 | 0.833 | 20.00 | 3.33 | 3.64 | 21.82 | 5.71 | 34.29 |

At an assumed 4 incidents a day and assumed 4-hour
handling (utilization about 0.667),
first-come-first-served waits about 8 hours in queue;
with an assumed 10% labelled high, high waits about
2.86 hours and low about 8.57 hours, but with an assumed
50% labelled high, high waits about 4 hours and low
about 12 hours -- priority inflation taxes the urgent
and starves the rest. Even a vanishingly rare high class
waits no less than the residual floor W0, about
2.67 hours here, because the job in progress is never
interrupted; only preemption, with its own restart cost,
breaks that floor. At an assumed 5 a day (utilization
about 0.833) the same assumed 10%/50% high shares give
high waits of about 3.64/5.71 hours and low waits of
about 21.8/34.3 hours against about 20 hours
first-come-first-served; the low-class penalty factor
over first-come-first-served is exactly 1/(1-rho_high)
(about 1.71 in the hottest row) and the
utilization-weighted mean wait is conserved -- priority
only moves waiting between classes, it never deletes it.
Correlated arrivals and heavier-tailed handling raise
W0, so these numbers are floors.

Com 4 incidentes assumidos por dia e atendimento
assumido de 4 horas (utilização de cerca de 0,667), a
ordem de chegada espera cerca de 8 horas em fila; com
10% assumidos rotulados como altos, a alta espera cerca
de 2,86 horas e a baixa cerca de 8,57 horas, mas com
50% assumidos rotulados como altos a alta espera cerca
de 4 horas e a baixa cerca de 12 horas -- inflação de
prioridade cobra dos urgentes e deixa o resto sem
atendimento. Nem classe alta raríssima espera menos que
o piso residual W0, cerca de 2,67 horas aqui, porque o
atendimento em curso nunca é interrompido; só preempção,
com seu custo de reinício, quebra esse piso. Com 5
assumidos por dia (utilização de cerca de 0,833), as
mesmas frações assumidas de 10%/50% dão esperas altas
de cerca de 3,64/5,71 horas e baixas de cerca de
21,8/34,3 horas contra cerca de 20 horas por ordem de
chegada; o fator de penalidade da classe baixa sobre a
ordem de chegada é exatamente 1/(1-rho_alta) (cerca de
1,71 na linha mais quente) e a espera média ponderada
pela utilização é conservada -- prioridade só move
espera entre classes, nunca a apaga. Chegadas
correlacionadas e atendimento de cauda mais pesada
elevam W0, logo estes números são pisos.

Reading: labelling everything urgent destroys the
priority. Consequences for the plan: every operations
plan states the fraction labelled high with an explicit
cap, queue wait by class, the residual floor, the
preemption rule with restart cost when one exists, and
the maximum low-class age before promotion; a queue with
no cap on urgents is declared as disguised
first-come-first-served, never as prioritization.

Leitura: rotular tudo como urgente destrói a prioridade.
Consequências para o plano: todo plano de operação
declara a fração rotulada como alta com teto explícito,
espera em fila por classe, piso residual, regra de
preempção com custo de reinício quando existir e idade
máxima da classe baixa antes de ela ser promovida; fila
sem teto de urgentes é declarada como ordem de chegada
disfarçada, nunca como priorização.

## Preemption restart cost: interrupting erases the interrupted / Custo de reinício da preempção: interromper apaga o interrompido

Exact Poisson-interruption arithmetic under stated
premises, not a claim about any real incident rate or
handling time. An assumed low-priority job needs an
assumed 4 hours of work; assumed high-priority incidents
arrive as a Poisson stream while it is being worked and
preempt it at once, each occupying the responder for an
assumed mean handling of 4 hours. Resume completes in
S + rate x S x H in expectation; restart from zero needs
one uninterrupted window and completes in
(exp(rate x S) - 1) x (1/rate + H); assumed hourly
checkpoints bound the loss to one segment, with
checkpoint cost assumed zero here. The table is expected
low-job completion in hours.

Aritmética exata de interrupções de Poisson sob premissas
assumidas, sem afirmar nada sobre taxa de incidentes ou
tempo de atendimento reais. Trabalho baixo assumido de
4 horas; incidentes altos assumidos chegam como fluxo de
Poisson enquanto ele é executado e preemptam de imediato,
cada um ocupando a pessoa por atendimento médio assumido
de 4 horas. Retomar conclui em S + taxa × S × H em
expectativa; reiniciar do zero precisa de uma janela
ininterrupta e conclui em (exp(taxa × S) − 1) ×
(1/taxa + H); checkpoints assumidos de hora em hora
limitam a perda a um segmento, com custo de checkpoint
assumido zero aqui. A tabela é a conclusão esperada do
trabalho baixo em horas.

| Assumed high/day / Altos assumidos/dia | rate x S / taxa × S | P(preempted) / P(preemptado) | Resume / Retoma | Restart / Reinicia | Hourly checkpoint / Checkpoint horário |
|---:|---:|---:|---:|---:|---:|
| 0.4 | 0.067 | 6.4% | 4.27 | 4.41 | 4.30 |
| 2.0 | 0.333 | 28.3% | 5.33 | 6.33 | 5.56 |
| 2.5 | 0.417 | 34.1% | 5.67 | 7.03 | 5.97 |
| 6.0 | 1.000 | 63.2% | 8.00 | 13.75 | 9.09 |
| 12.0 | 2.000 | 86.5% | 12.00 | 38.33 | 15.57 |

At assumed high rates of 0.4/2.0/2.5 a day -- the
assumed 10%/50% high shares of the assumed 4 a day and
50% of the assumed 5 a day in the priority section --
restart wastes about 0.15/1.00/1.36 hours over resume
and assumed hourly checkpoints recover most of it. The
bill explodes once rate x S passes one: at an assumed
6 high a day restart takes about 13.75 hours against
8.00 with resume, and at an assumed 12 a day about 38.3
against 12.0 -- the low job is not slow, it is
repeatedly erased, and even hourly checkpoints leave
about 15.57 hours there.

Nas taxas altas assumidas de 0,4/2,0/2,5 por dia -- as
frações altas assumidas de 10%/50% dos 4 assumidos por
dia e 50% dos 5 assumidos por dia da seção de
prioridade -- reiniciar desperdiça cerca de
0,15/1,00/1,36 horas sobre retomar e checkpoints
assumidos de hora em hora recuperam a maior parte. A
conta explode quando taxa × S passa de um: a 6 altos
assumidos por dia reiniciar leva cerca de 13,75 horas
contra 8,00 retomando, e a 12 assumidos por dia cerca
de 38,3 contra 12,0 -- o trabalho baixo não está lento,
está sendo apagado repetidamente, e mesmo checkpoints
horários deixam cerca de 15,57 horas ali.

Reading: preemption is only bought with resumable
state. Consequences for the plan: every operations plan
states the preemption rule, whether interrupted work
resumes or restarts, checkpoint interval and cost,
expected low-job completion at the assumed high rates,
and the high-rate ceiling above which the low class is
declared starved; preemption without resumable state is
declared as deleting the low class, never as
prioritization.

Leitura: preempção só se compra com estado retomável.
Consequências para o plano: todo plano de operação
declara regra de preempção, se o trabalho interrompido
retoma ou reinicia, intervalo e custo de checkpoint,
conclusão esperada do trabalho baixo nas taxas altas
assumidas e teto de taxa alta acima do qual a classe
baixa é declarada faminta; preempção sem estado
retomável é declarada como exclusão da classe baixa,
nunca como priorização.

## Shift handover: a long incident is retold, and each retelling can drop a fact / Passagem de turno: incidente longo é recontado, e cada reconto pode derrubar um fato

Exact boundary-crossing arithmetic under assumed
premises, with no claim about any real shift length,
incident duration or handover quality. An assumed
incident of duration D starts at a uniform phase inside
an assumed shift of length L, so expected handovers are
exactly D/L and the chance of at least one is
min(1, D/L). Each assumed handover adds an assumed
serial re-brief of 0.5 hours and carries an assumed
independent probability q = 0.10 of dropping a critical
fact; with D = kL + r the count is k or k+1, so the drop
chance is exact. The table uses the assumed 12-hour
shift.

Aritmética exata de cruzamento de fronteira sob premissas
assumidas, sem afirmar nada sobre turno, duração de
incidente ou qualidade de passagem reais. Incidente
assumido de duração D começa em fase uniforme dentro de
turno assumido de comprimento L, logo as passagens
esperadas são exatamente D/L e a probabilidade de pelo
menos uma é min(1, D/L). Cada passagem assumida
acrescenta reexplicação serial assumida de 0,5 hora e
carrega probabilidade assumida independente q = 0,10 de
derrubar um fato crítico; com D = kL + r a contagem é k
ou k+1, logo a probabilidade de queda é exata. A tabela
usa o turno assumido de 12 horas.

| Assumed duration (h) / Duração assumida (h) | Expected handovers / Passagens esperadas | P(at least one) / P(pelo menos uma) | Re-brief (h) / Reexplicação (h) | P(dropped fact) / P(fato derrubado) |
|---:|---:|---:|---:|---:|
| 2 | 0.167 | 16.7% | 0.08 | 1.67% |
| 4 | 0.333 | 33.3% | 0.17 | 3.33% |
| 8 | 0.667 | 66.7% | 0.33 | 6.67% |
| 12 | 1.000 | 100% | 0.50 | 10.0% |
| 24 | 2.000 | 100% | 1.00 | 19.0% |
| 48 | 4.000 | 100% | 2.00 | 34.4% |

Every assumed incident lasting a full assumed shift or
more is handed over with certainty, and the re-brief
overhead is a constant assumed fraction of duration
(about 4.17% here) while the drop chance keeps growing
with duration. For an assumed 24-hour incident, assumed
8/12/24-hour shifts expect 3/2/1 handovers, 1.5/1.0/0.5
hours of re-brief and drop chances of about
27.1/19.0/10.0% -- longer shifts buy fewer handovers,
with any fatigue cost outside this arithmetic and
declared separately. Cutting the assumed drop
probability from 0.10 to an assumed structured, written
0.02 cuts the assumed 48-hour drop chance from about
34.4% to about 7.8%.

Todo incidente assumido que dura um turno assumido
inteiro ou mais é passado com certeza, e a sobrecarga de
reexplicação é fração assumida constante da duração
(cerca de 4,17% aqui) enquanto a probabilidade de queda
segue crescendo com a duração. Para incidente assumido
de 24 horas, turnos assumidos de 8/12/24 horas esperam
3/2/1 passagens, 1,5/1,0/0,5 horas de reexplicação e
quedas de cerca de 27,1/19,0/10,0% -- turno mais longo
compra menos passagens, com qualquer custo de fadiga
fora desta aritmética e declarado à parte. Reduzir a
probabilidade assumida de queda de 0,10 para 0,02
assumido estruturado e escrito corta a queda do
incidente assumido de 48 horas de cerca de 34,4% para
cerca de 7,8%.

Reading: the written incident log, not memory, survives
the boundary. Consequences for the plan: every
operations plan states shift length, expected handovers
by incident duration, re-brief time, drop probability
per handover with and without a structured log, shift
overlap and a continuous incident owner when one exists;
a verbal-only handover is declared as scheduled fact
loss, never as continuity.

Leitura: é o registro escrito do incidente, não a
memória, que sobrevive à fronteira. Consequências para o
plano: todo plano de operação declara comprimento de
turno, passagens esperadas por duração de incidente,
tempo de reexplicação, probabilidade de queda por
passagem com e sem registro estruturado, sobreposição
entre turnos e dono contínuo do incidente quando
existir; passagem só verbal é declarada como perda de
fato programada, nunca como continuidade.

## Shift fatigue: a longer shift buys fewer handovers and pays in error hazard / Fadiga de turno: turno mais longo compra menos passagens e paga em risco de erro

Exact integral of an assumed exponentially growing
error hazard, with no claim about any real operator,
shift or error rate. The assumed hazard of a critical
error at hour t into a shift is lambda0 x 2^(t/H): it
starts at an assumed baseline lambda0 per hour and
doubles every assumed H hours of continuous duty, with
no rest, circadian or task effect -- those sit outside
this arithmetic and are declared separately. Expected
errors in an assumed shift of length L are exactly
lambda0 x (H/ln 2) x (2^(L/H) - 1), and covering an
assumed 24-hour day takes 24/L shifts, each assumed to
start fresh. The table uses assumed lambda0 = 0.01 per
hour and assumed H = 8 hours.

Integral exata de risco de erro assumido crescendo
exponencialmente, sem afirmar nada sobre operador,
turno ou taxa de erro reais. O risco assumido de erro
crítico na hora t do turno é lambda0 x 2^(t/H): começa
em linha de base assumida lambda0 por hora e dobra a
cada H horas assumidas de serviço contínuo, sem
descanso, ritmo circadiano ou efeito de tarefa --
esses ficam fora desta aritmética e são declarados à
parte. Erros esperados em turno assumido de comprimento
L são exatamente lambda0 x (H/ln 2) x (2^(L/H) - 1), e
cobrir um dia assumido de 24 horas pede 24/L turnos,
cada um assumido começando descansado. A tabela usa
lambda0 assumido de 0,01 por hora e H assumido de
8 horas.

| Assumed shift (h) / Turno assumido (h) | Expected errors per shift / Erros esperados por turno | Expected errors per covered day / Erros esperados por dia coberto | P(at least one per day) / P(pelo menos um por dia) | Average hazard x baseline / Risco médio x linha de base | End hazard x baseline / Risco final x linha de base | Share in second half / Parcela na segunda metade |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 0.115 | 0.346 | 29.3% | 1.44 | 2.00 | 58.6% |
| 12 | 0.211 | 0.422 | 34.4% | 1.76 | 2.83 | 62.7% |
| 16 | 0.346 | 0.519 | 40.5% | 2.16 | 4.00 | 66.7% |
| 24 | 0.808 | 0.808 | 55.4% | 3.37 | 8.00 | 73.9% |

Covering the same assumed day with longer shifts
expects more errors, not fewer, even though handovers
fall: the assumed chance of at least one critical
error in the day rises from about 29.3% at assumed
8-hour shifts to about 55.4% at an assumed 24-hour
shift, and most expected errors concentrate in the
second half of each shift. The assumed doubling time
dominates the answer: for an assumed 24-hour shift,
assumed H of 6/8/12 hours gives about 1.298/0.808/
0.519 expected errors and about 72.7/55.4/40.5%
chance of at least one, so H is a quantity to measure
in the real operation, never a constant to borrow from
this table.

Cobrir o mesmo dia assumido com turnos mais longos
espera mais erros, não menos, mesmo com menos
passagens: a probabilidade assumida de pelo menos um
erro crítico no dia sobe de cerca de 29,3% em turnos
assumidos de 8 horas para cerca de 55,4% em turno
assumido de 24 horas, e a maioria dos erros esperados
se concentra na segunda metade de cada turno. O tempo
de duplicação assumido domina a resposta: no turno
assumido de 24 horas, H assumido de 6/8/12 horas dá
cerca de 1,298/0,808/0,519 erros esperados e cerca de
72,7/55,4/40,5% de pelo menos um, logo H é quantidade
a medir na operação real, nunca constante emprestada
desta tabela.

Reading: handover loss and fatigue loss pull shift
length in opposite directions, and neither account may
be shown alone. Consequences for the plan: every
operations plan states shift length together with the
assumed or measured fatigue curve, hazard per hour of
continuous duty, breaks and rest that do or do not
reset the fatigue clock, and the explicit trade between
handovers avoided and fatigue errors added; a long
shift justified only by fewer handovers is declared
half an economy, never as continuity.

Leitura: perda por passagem e perda por fadiga puxam o
comprimento do turno em direções opostas, e nenhuma das
duas contas pode ser mostrada sozinha. Consequências
para o plano: todo plano de operação declara
comprimento de turno junto com a curva de fadiga
assumida ou medida, risco por hora de serviço
contínuo, pausas e descanso que reiniciam ou não o
relógio de fadiga, e o compromisso explícito entre
passagens evitadas e erros de fadiga acrescentados;
turno longo justificado só por menos passagens é
declarado economia pela metade, nunca como
continuidade.

## Rest and recovery: rest between shifts does not reset the fatigue clock / Descanso e recuperação: o descanso entre turnos não zera o relógio de fadiga

Exact steady state of an assumed fatigue-age account,
with no claim about any real operator, roster or error
rate. Fatigue is an assumed effective age a, in hours
of continuous-duty equivalent: an assumed shift of
length L adds L to the age, and assumed rest of length
R decays it by the assumed factor 2^(-R/Hr), Hr the
assumed recovery half-life. Repeated cycles settle at
the exact steady starting age a* = L x d/(1-d) with
d = 2^(-R/Hr) -- never zero for any finite assumed
rest. The assumed hazard lambda0 x 2^(t/H) then starts
each shift already multiplied by 2^(a*/H), so expected
errors per shift are exactly the fresh-shift value
times that multiplier. The table uses assumed L = 12
hours, assumed lambda0 = 0.01 per hour, assumed H = 8
hours and assumed Hr = 8 hours; a fresh assumed shift
expects about 0.211 errors.

Regime estacionário exato de conta assumida de idade de
fadiga, sem afirmar nada sobre operador, escala ou
taxa de erro reais. A fadiga é idade efetiva assumida
a, em horas equivalentes de serviço contínuo: turno
assumido de comprimento L soma L à idade, e descanso
assumido de comprimento R a decai pelo fator assumido
2^(-R/Hr), Hr a meia-vida assumida de recuperação.
Ciclos repetidos estacionam na idade inicial exata
a* = L x d/(1-d), com d = 2^(-R/Hr) -- nunca zero para
qualquer descanso assumido finito. O risco assumido
lambda0 x 2^(t/H) então começa cada turno já
multiplicado por 2^(a*/H), logo os erros esperados por
turno são exatamente o valor do turno descansado vezes
esse multiplicador. A tabela usa L assumido de 12
horas, lambda0 assumido de 0,01 por hora, H assumido
de 8 horas e Hr assumido de 8 horas; turno assumido
descansado espera cerca de 0,211 erros.

| Assumed rest (h) / Descanso assumido (h) | Steady starting age (h) / Idade inicial estacionária (h) | Hazard x fresh / Risco x descansado | Expected errors per shift / Erros esperados por turno | P(at least one per shift) / P(pelo menos um por turno) |
|---:|---:|---:|---:|---:|
| 8 | 12.00 | 2.83 | 0.597 | 44.9% |
| 12 | 6.56 | 1.77 | 0.373 | 31.1% |
| 16 | 4.00 | 1.41 | 0.298 | 25.8% |
| 24 | 1.71 | 1.16 | 0.245 | 21.7% |
| 48 | 0.19 | 1.02 | 0.215 | 19.3% |

The assumed 12-on/12-off rotation never starts fresh:
it settles at a starting age of about 6.56 assumed
hours and runs at about 1.77 times the fresh hazard
indefinitely, and even an assumed full day off leaves
about a 16% penalty. Holding the penalty to an assumed
10% needs about 28.6 assumed hours of rest, to an
assumed 25% about 20.0 and to an assumed 5% about
35.8. The assumed recovery half-life dominates the
answer: at assumed 12 hours of rest, assumed Hr of
4/8/12/24 hours multiplies the hazard by about
1.16/1.77/2.83/12.3, so Hr is a quantity to measure
in the real operation, never a constant to borrow
from this table.

A escala assumida de 12 por 12 nunca começa
descansada: estaciona em idade inicial de cerca de
6,56 horas assumidas e roda a cerca de 1,77 vez o
risco descansado indefinidamente, e mesmo um dia
inteiro assumido de folga deixa penalidade de cerca
de 16%. Segurar a penalidade em 10% assumidos pede
cerca de 28,6 horas assumidas de descanso, em 25%
assumidos cerca de 20,0 e em 5% assumidos cerca de
35,8. A meia-vida assumida de recuperação domina a
resposta: com descanso assumido de 12 horas, Hr
assumido de 4/8/12/24 horas multiplica o risco por
cerca de 1,16/1,77/2,83/12,3, logo Hr é quantidade a
medir na operação real, nunca constante emprestada
desta tabela.

Reading: shift length, handover loss and rest are one
roster account, and rest treated as a full reset
understates the hazard of every shift after the first.
Consequences for the plan: every operations plan
states shift length and rest length together, the
assumed or measured recovery half-life, the steady
starting age and hazard multiplier of the roster,
consecutive shifts before a long rest, and the
penalty target the rest is sized to meet.

Leitura: comprimento de turno, perda por passagem e
descanso são uma só conta de escala, e descanso
tratado como zeragem completa subestima o risco de
todo turno depois do primeiro. Consequências para o
plano: todo plano de operação declara comprimento de
turno e de descanso juntos, meia-vida de recuperação
assumida ou medida, idade inicial estacionária e
multiplicador de risco da escala, turnos consecutivos
antes de descanso longo e a meta de penalidade que o
descanso é dimensionado para cumprir.

## Circadian night: the same shift is not the same shift at night / Noite circadiana: o mesmo turno não é o mesmo turno à noite

Exact piecewise integral of an assumed hazard, not a
claim about any real operator, roster or error rate.
The assumed fatigue hazard lambda0 x 2^(t/H), at t
hours into a fresh shift, is multiplied by an assumed
factor k inside an assumed night window of the clock
and by 1 outside it, so expected errors depend on
where the shift sits on the clock, not only on its
length. The table uses assumed lambda0 = 0.01 per
hour, assumed H = 8 hours, an assumed night window
of 00:00-06:00 and assumed k = 2.

Integral exata por trechos de risco assumido, sem
afirmar nada sobre operador, escala ou taxa de erro
reais. O risco assumido de fadiga lambda0 x 2^(t/H),
a t horas de turno descansado, é multiplicado por
fator assumido k dentro de janela noturna assumida
do relógio e por 1 fora dela, logo os erros
esperados dependem de onde o turno cai no relógio,
não só do comprimento. A tabela usa lambda0 assumido
de 0,01 por hora, H assumido de 8 horas, janela
noturna assumida de 00:00-06:00 e k assumido de 2.

| Assumed shift start-length (h) / Início-comprimento assumidos do turno (h) | Night hours / Horas noturnas | Expected errors per shift / Erros esperados por turno | P(at least one per shift) / P(pelo menos um por turno) | x no night factor / x sem fator noturno | Share at night / Parcela à noite |
|---|---:|---:|---:|---:|---:|
| 06:00, 8 | 0 | 0.115 | 10.9% | 1.00 | 0.0% |
| 14:00, 8 | 0 | 0.115 | 10.9% | 1.00 | 0.0% |
| 22:00, 8 | 6 | 0.209 | 18.9% | 1.81 | 89.6% |
| 07:00, 12 | 0 | 0.211 | 19.0% | 1.00 | 0.0% |
| 19:00, 12 | 6 | 0.332 | 28.3% | 1.58 | 73.0% |

The assumed 22:00-06:00 shift expects about 1.81
times the same shift with no night factor, and about
89.6% of its expected errors fall in the assumed
night window, which is 75% of its hours but its
last, most fatigued hours. Alignment alone moves the
covered day: three assumed fresh 8-hour shifts
covering 24 hours expect about 0.425/0.431/0.436/
0.440 errors per day at assumed rotation offsets of
0/2/4/6 hours, with the same assumed night hours
covered, because the growing fatigue hazard weights
night hours late in a shift more than night hours
early in one. The assumed night multiplier dominates
the reference assumed 22:00 shift: assumed k of
1/1.5/2/3 gives about 0.115/0.162/0.209/0.303
expected errors, so k and the night window are
quantities to measure in the real operation, never
constants to borrow from this table.

O turno assumido de 22:00-06:00 espera cerca de 1,81
vez o mesmo turno sem fator noturno, e cerca de
89,6% dos erros esperados caem na janela noturna
assumida, que é 75% das horas mas as últimas, mais
fatigadas. Só o alinhamento move o dia coberto: três
turnos assumidos descansados de 8 horas cobrindo 24
horas esperam cerca de 0,425/0,431/0,436/0,440 erros
por dia com deslocamentos assumidos de rotação de
0/2/4/6 horas, com as mesmas horas noturnas
assumidas cobertas, porque o risco crescente de
fadiga pesa horas noturnas no fim do turno mais que
no começo. O multiplicador noturno assumido domina o
turno assumido de referência das 22:00: k assumido
de 1/1,5/2/3 dá cerca de 0,115/0,162/0,209/0,303
erros esperados, logo k e a janela noturna são
quantidades a medir na operação real, nunca
constantes emprestadas desta tabela.

Reading: shift length, rest and clock position are
one roster account, and a roster that treats every
shift as identical hides its night hazard.
Consequences for the plan: every operations plan
states shift start times on the clock together with
shift length and rest, the assumed or measured night
window and multiplier, expected errors by shift
position, and the rotation offset chosen.

Leitura: comprimento de turno, descanso e posição
no relógio são uma só conta de escala, e escala que
trata todo turno como idêntico esconde o próprio
risco noturno. Consequências para o plano: todo
plano de operação declara horários de início no
relógio junto com comprimento e descanso, janela e
multiplicador noturnos assumidos ou medidos, erros
esperados por posição do turno e o deslocamento de
rotação escolhido.

## Independent check: a second pair of eyes is only as good as its independence / Conferência independente: um segundo par de olhos só vale a própria independência

Exact beta-factor arithmetic on assumed premises, not
a claim about any real operator, procedure or error
rate. An assumed critical action carries an assumed
error probability p; an assumed checker catches an
error with assumed probability d when genuinely
independent; an assumed common-cause share beta of
errors defeats every checker at once, so the escape
fraction given an error is exactly
beta + (1-beta) x (1-d) for one checker. The table
uses assumed p = 0.01, assumed d = 0.9 and an assumed
1,000 critical actions a year.

Aritmética exata de fator beta sobre premissas
assumidas, sem afirmar nada sobre operador,
procedimento ou taxa de erro reais. Uma ação crítica
assumida carrega probabilidade assumida de erro p;
um conferente assumido pega um erro com probabilidade
assumida d quando genuinamente independente; uma
parcela assumida de causa comum beta dos erros
derrota todos os conferentes de uma vez, logo a
fração de escape dado um erro é exatamente
beta + (1-beta) x (1-d) para um conferente. A tabela
usa p assumido de 0,01, d assumido de 0,9 e 1.000
ações críticas assumidas por ano.

| Assumed common-cause share beta / Parcela assumida de causa comum beta | Escape fraction given error / Fração de escape dado erro | Escape per action / Escape por ação | Reduction vs no check / Redução sem conferência | Expected escapes/year / Escapes esperados/ano | P(at least one/year) / P(pelo menos um/ano) |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.100 | 0.00100 | 10.00x | 1.00 | 63.2% |
| 0.05 | 0.145 | 0.00145 | 6.90x | 1.45 | 76.6% |
| 0.10 | 0.190 | 0.00190 | 5.26x | 1.90 | 85.1% |
| 0.25 | 0.325 | 0.00325 | 3.08x | 3.25 | 96.1% |
| 0.50 | 0.550 | 0.00550 | 1.82x | 5.50 | 99.6% |
| 0.90 | 0.910 | 0.00910 | 1.10x | 9.10 | 99.99% |

Extra checkers hit the floor fast: at assumed beta
0.1, zero/one/two/three assumed checkers leave escape
fractions of about 1.0/0.19/0.109/0.101 against the
0.10 floor no headcount crosses. Coverage is the
other silent term: even at assumed beta 0, checking
an assumed 50/80/90/99/100% of actions leaves escape
fractions of about 0.55/0.28/0.19/0.109/0.10 -- an
assumed 90% coverage equals full coverage at assumed
beta 0.1. A tenfold escape target is arithmetically
impossible once assumed beta reaches 0.1; below it,
the required assumed detection is 0.90 at beta 0,
about 0.947 at beta 0.05 and about 0.989 at beta
0.09. Beta and coverage are quantities to measure,
by seeded-error audits and coverage logs, never
constants borrowed from this table.

Conferentes extras batem no piso rápido: com beta
assumido de 0,1, zero/um/dois/três conferentes
assumidos deixam frações de escape de cerca de
1,0/0,19/0,109/0,101 contra o piso de 0,10 que
nenhuma contagem de pessoas cruza. A cobertura é o
outro termo silencioso: mesmo com beta assumido de
0, conferir 50/80/90/99/100% assumidos das ações
deixa frações de escape de cerca de
0,55/0,28/0,19/0,109/0,10 -- cobertura assumida de
90% iguala cobertura total com beta assumido de 0,1.
Uma meta de escape dez vezes menor é aritmeticamente
impossível quando beta assumido chega a 0,1; abaixo
disso, a detecção assumida exigida é 0,90 com beta 0,
cerca de 0,947 com beta 0,05 e cerca de 0,989 com
beta 0,09. Beta e cobertura são quantidades a medir,
por auditorias com erros plantados e registros de
cobertura, nunca constantes emprestadas desta tabela.

Reading: independence and coverage, not checker
headcount, set the escape rate, and a checker sharing
the same premise, data, tool or tired night shift
shares the cause. Consequences for the plan: every
operations plan states which actions are checked and
the coverage fraction, what makes the check
independent (person, data, tool and time, one by
one), the assumed or measured beta and detection
probability, and the escape target with its
feasibility against beta.

Leitura: independência e cobertura, não a contagem de
conferentes, definem a taxa de escape, e conferente
que compartilha a mesma premissa, dados, ferramenta
ou turno noturno cansado compartilha a causa.
Consequências para o plano: todo plano de operação
declara quais ações são conferidas e a fração de
cobertura, o que torna a conferência independente
(pessoa, dados, ferramenta e momento, um a um), beta
e probabilidade de detecção assumidos ou medidos, e
a meta de escape com a viabilidade dela contra beta.

## Skill decay: training is a perishable / Decaimento de habilidade: treinamento é perecível

Exact exponential-decay arithmetic on assumed
premises, not a claim about any real operator,
procedure or training programme. Assumed readiness
just after an assumed refresher is 1 and decays
toward an assumed retained floor f with an assumed
half-life H months: R(t) = f + (1-f) x 2^(-t/H).
The worst moment is the end of the assumed
refresher interval T, just before the next drill;
the average over the interval is what an incident
arriving uniformly in time meets. The table uses
assumed f = 0.5.

Aritmética exata de decaimento exponencial sobre
premissas assumidas, sem afirmar nada sobre
operador, procedimento ou programa de treinamento
reais. A prontidão assumida logo após uma
reciclagem assumida é 1 e decai rumo a um piso
retido assumido f com meia-vida assumida H meses:
R(t) = f + (1-f) x 2^(-t/H). O pior momento é o
fim do intervalo assumido de reciclagem T, logo
antes do próximo exercício; a média no intervalo é
o que um incidente que chega uniformemente no
tempo encontra. A tabela usa f assumido de 0,5.

| Assumed half-life H (months) / Meia-vida assumida H (meses) | Assumed interval T (months) / Intervalo assumido T (meses) | Worst readiness / Prontidão pior | Average readiness / Prontidão média |
|---:|---:|---:|---:|
| 3 | 12 | 0.531 | 0.669 |
| 6 | 1 | 0.945 | 0.972 |
| 6 | 3 | 0.854 | 0.923 |
| 6 | 6 | 0.750 | 0.861 |
| 6 | 12 | 0.625 | 0.770 |
| 12 | 12 | 0.750 | 0.861 |
| 24 | 12 | 0.854 | 0.923 |

Holding even the worst moment at an assumed 0.9
needs an interval of at most about 0.322 x H:
about 0.97/1.93/3.86/7.73 assumed months at assumed
H = 3/6/12/24, so an annual refresher meets an
assumed 0.9 worst-case target under none of these
assumed half-lives. Staggering is the cheap lever:
at assumed H = 6 on an assumed annual cycle, an
assumed team of 1/2/4/6/12 with evenly staggered
drills keeps a freshest member at worst readiness
of about 0.625/0.750/0.854/0.897/0.945 -- an
assumed team of 4 gets the quarterly numbers
without drilling anyone more often, provided the
freshest member is actually the one called. The
floor dominates the long run: at assumed H = 6
and T = 12, assumed floors of 0/0.25/0.5/0.75
leave worst readiness of about
0.250/0.438/0.625/0.813. Half-life and floor are
quantities to measure, by scored exercises at
varied times since training, never constants
borrowed from this table.

Manter até o pior momento num 0,9 assumido pede
intervalo de no máximo cerca de 0,322 x H: cerca
de 0,97/1,93/3,86/7,73 meses assumidos com H
assumido de 3/6/12/24, logo uma reciclagem anual
cumpre uma meta assumida de pior caso de 0,9 sob
nenhuma dessas meias-vidas assumidas. Escalonar é
a alavanca barata: com H assumido de 6 num ciclo
anual assumido, uma equipe assumida de 1/2/4/6/12
com exercícios uniformemente escalonados mantém um
membro mais fresco com prontidão pior de cerca de
0,625/0,750/0,854/0,897/0,945 -- uma equipe
assumida de 4 obtém os números trimestrais sem
exercitar ninguém com mais frequência, desde que o
membro mais fresco seja de fato o chamado. O piso
domina o longo prazo: com H assumido de 6 e
T = 12, pisos assumidos de 0/0,25/0,5/0,75 deixam
prontidão pior de cerca de 0,250/0,438/0,625/0,813.
Meia-vida e piso são quantidades a medir, por
exercícios pontuados em tempos variados desde o
treinamento, nunca constantes emprestadas desta
tabela.

Reading: the certificate says trained, the calendar
says how much is left, and what a procedure
retains without practice matters as much as the
drill calendar. Consequences for the plan: every
operations plan states the refresher interval per
role, the assumed or measured half-life and
retained floor, the worst and average readiness
the interval implies, the stagger across the team
and who is called first, and the target with its
feasibility against the interval.

Leitura: o certificado diz treinado, o calendário
diz quanto restou, e o que um procedimento retém
sem prática importa tanto quanto o calendário de
exercícios. Consequências para o plano: todo plano
de operação declara o intervalo de reciclagem por
função, meia-vida e piso retido assumidos ou
medidos, a prontidão pior e média que o intervalo
implica, o escalonamento na equipe e quem é
chamado primeiro, e a meta com a viabilidade dela
contra o intervalo.

## Version skew: 90% updated is almost never all updated / Desencontro de versões: 90% atualizado quase nunca é tudo atualizado

Exact binomial/geometric arithmetic on assumed
premises, not a claim about any real fleet, site or
update mechanism. If each of N assumed sites is
independently on the assumed current version with
assumed probability p after an assumed rollout
window, the whole fleet is current with probability
p^N and the expected number of stale sites is
N(1-p).

Aritmética exata binomial/geométrica sobre premissas
assumidas, sem afirmar nada sobre frota, sítio ou
mecanismo de atualização reais. Se cada um de N
sítios assumidos está independentemente na versão
atual assumida com probabilidade assumida p após uma
janela assumida de implantação, a frota inteira está
atual com probabilidade p^N e o número esperado de
sítios defasados é N(1-p).

| Assumed per-site p / p assumido por sítio | Assumed fleet N / Frota assumida N | Probability all current / Probabilidade de tudo atual | Expected stale sites / Sítios defasados esperados |
|---:|---:|---:|---:|
| 0.8 | 25 | 0.004 | 5.0 |
| 0.9 | 10 | 0.349 | 1.0 |
| 0.9 | 25 | 0.072 | 2.5 |
| 0.9 | 50 | 0.005 | 5.0 |
| 0.95 | 25 | 0.277 | 1.25 |
| 0.99 | 25 | 0.778 | 0.25 |
| 0.99 | 100 | 0.366 | 1.0 |

Holding the whole fleet current with assumed
probability 0.9 needs per-site p of at least about
0.9895/0.9958/0.9979/0.9989 at assumed
N = 10/25/50/100: the per-site bar rises with fleet
size. Retries converge slowly at the tail: with
assumed per-round success 0.5 and independent
rounds, an assumed fleet of 25 is fully current
after assumed 5/7/10 rounds only about
45.2%/82.2%/97.6% of the time (expected rounds to
full convergence about 6.01), against about 2.18 at
assumed per-round 0.9. Mixed versions meet each
other: a random pair of sites disagrees with
assumed probability 2p(1-p), about 18.0% at assumed
p = 0.9 and about 9.5% at assumed p = 0.95.
Independence is itself an assumption to test: a
shared cause correlates staleness and makes p^N
optimistic.

Manter a frota inteira atual com probabilidade
assumida de 0,9 pede p por sítio de pelo menos
cerca de 0,9895/0,9958/0,9979/0,9989 com N assumido
de 10/25/50/100: a régua por sítio sobe com o
tamanho da frota. Repetições convergem devagar na
cauda: com sucesso assumido por rodada de 0,5 e
rodadas independentes, uma frota assumida de 25 está
inteira atual após 5/7/10 rodadas assumidas só cerca
de 45,2%/82,2%/97,6% do tempo (rodadas esperadas
até a convergência completa cerca de 6,01), contra
cerca de 2,18 com 0,9 assumido por rodada. Versões
mistas se encontram: um par aleatório de sítios
discorda com probabilidade assumida 2p(1-p), cerca
de 18,0% com p assumido de 0,9 e cerca de 9,5% com
p assumido de 0,95. A independência é ela mesma uma
premissa a testar: uma causa compartilhada
correlaciona a defasagem e torna p^N otimista.

Reading: a dashboard reading "90% updated" and a
fleet actually running one version are different
statements, and the last site, not the average
site, sets the convergence clock. Consequences for
the plan: every rollout states the assumed or
measured per-site p, the correlation across sites,
the all-current probability and expected stale
sites at the real fleet size, the rounds to full
convergence, and how the system behaves in the
mixed state.

Leitura: um painel dizendo "90% atualizado" e uma
frota rodando de fato uma única versão são
afirmações diferentes, e o último sítio, não o
sítio médio, marca o relógio da convergência.
Consequências para o plano: toda implantação
declara o p por sítio assumido ou medido, a
correlação entre sítios, a probabilidade de frota
inteira atual e sítios defasados esperados no
tamanho real da frota, as rodadas até a convergência
completa, e como o sistema se comporta no estado
misto.

## Canary rollout: a small first wave only catches loud defects / Implantação canário: uma primeira onda pequena só pega defeito barulhento

Exact binomial arithmetic on assumed premises, not a
claim about any real fleet, defect or update
mechanism. Suppose a defective version is present
and each assumed canary site independently reveals
it during the assumed observation window with
assumed probability q; a canary of n assumed sites
detects it with probability 1 - (1-q)^n.

Aritmética binomial exata sobre premissas assumidas,
sem afirmar nada sobre frota, defeito ou mecanismo
de atualização reais. Supondo uma versão defeituosa
presente e cada sítio canário assumido revelando-a
independentemente na janela assumida de observação
com probabilidade assumida q, um canário de n sítios
assumidos detecta com probabilidade 1 - (1-q)^n.

| Assumed q / q assumido | Assumed canary sites / Sítios canário assumidos | Probability detected / Probabilidade de detectar | Expected exposed of assumed 100 / Expostos esperados de 100 assumidos |
|---:|---:|---:|---:|
| 0.01 | 25 | 0.222 | 83.3 |
| 0.05 | 10 | 0.401 | 63.9 |
| 0.1 | 3 | 0.271 | 73.7 |
| 0.1 | 5 | 0.410 | 61.1 |
| 0.1 | 10 | 0.651 | 41.4 |
| 0.1 | 25 | 0.928 | 30.4 |
| 0.25 | 5 | 0.763 | 27.5 |

Reaching assumed 90% detection needs about
230/45/22/9 canary sites at assumed
q = 0.01/0.05/0.1/0.25 -- more than the whole
assumed fleet of 100 in the quietest case. Expected
exposure is not monotone in canary size, because
every canary site is itself exposed: the
exposure-minimising canary is about 44/30/21/11
assumed sites at those q values, still leaving about
80.0/45.0/29.6/14.8 expected exposed.

Chegar a detecção assumida de 90% pede cerca de
230/45/22/9 sítios canário com q assumido de
0,01/0,05/0,1/0,25 -- mais que a frota assumida
inteira de 100 no caso mais silencioso. A exposição
esperada não é monotônica no tamanho do canário,
porque cada sítio canário está ele mesmo exposto: o
canário que minimiza exposição é de cerca de
44/30/21/11 sítios assumidos nesses valores de q,
ainda deixando cerca de 80,0/45,0/29,6/14,8 expostos
esperados.

Reading: a canary buys detection only against
defects loud enough, in the window allowed, at the
sites chosen. Consequences for the plan: every
staged rollout states the assumed or measured q,
the window length, how representative the canary
sites are, the detection probability and expected
exposure at the real fleet size, and what a silent
canary actually proves.

Leitura: um canário compra detecção só contra
defeitos barulhentos o bastante, na janela
permitida, nos sítios escolhidos. Consequências para
o plano: toda implantação escalonada declara q
assumido ou medido, duração da janela,
representatividade dos sítios canário, probabilidade
de detecção e exposição esperada no tamanho real da
frota, e o que um canário silencioso de fato prova.

## Rollback: reversing a bad version is a fleet operation / Rollback: reverter uma versão ruim é operação de frota

Exact arithmetic on assumed premises, not a claim
about any real fleet or update mechanism. Suppose an
assumed fleet of 100 sites already runs a defective
version and rollback reverts sites at an assumed
steady rate r per hour, so the exposed count falls
linearly and exposure while reverting is the
triangle 100^2/(2r) assumed site-hours.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre frota ou mecanismo de atualização
reais. Supondo uma frota assumida de 100 sítios já
rodando uma versão defeituosa e o rollback revertendo
sítios a uma taxa assumida constante r por hora, os
expostos caem linearmente e a exposição enquanto
reverte é o triângulo 100^2/(2r) sítio-horas
assumidos.

| Assumed rate r (sites/hour) / Taxa assumida r (sítios/hora) | Hours to revert all / Horas p/ reverter todos | Hours to 90% / Horas p/ 90% | Exposure while reverting (site-hours) / Exposição revertendo (sítio-horas) |
|---:|---:|---:|---:|
| 1 | 100 | 90 | 5,000 |
| 5 | 20 | 18 | 1,000 |
| 10 | 10 | 9 | 500 |
| 25 | 4 | 3.6 | 200 |

Decision delay before rollback starts exposes the
whole assumed fleet: assumed delays of 0.25/1/6/24
hours cost about 25/100/600/2,400 assumed
site-hours, so an assumed 6-hour decision delay
outweighs the entire revert triangle at assumed
r = 10, and speeding rollback from assumed r = 10
to 25 then cuts total exposure only from about
1,100 to 800 assumed site-hours. If an assumed
fraction f of sites cannot be reached by the push,
1/5/10/20 assumed sites stay exposed indefinitely
at assumed f = 0.01/0.05/0.1/0.2, accruing about
168/840/1,680/3,360 assumed site-hours over an
assumed 168-hour horizon, dwarfing the reachable
triangle of about 490/451/405/320 at assumed
r = 10.

O atraso de decisão antes de o rollback começar
expõe a frota assumida inteira: atrasos assumidos de
0,25/1/6/24 horas custam cerca de 25/100/600/2.400
sítio-horas assumidos, logo um atraso assumido de
decisão de 6 horas supera o triângulo inteiro de
reversão com r assumido de 10, e acelerar o rollback
de r assumido de 10 para 25 corta então a exposição
total só de cerca de 1.100 para 800 sítio-horas
assumidos. Se uma fração assumida f dos sítios não é
alcançada pelo envio, 1/5/10/20 sítios assumidos
ficam expostos indefinidamente com f assumido de
0,01/0,05/0,1/0,2, acumulando cerca de
168/840/1.680/3.360 sítio-horas assumidos num
horizonte assumido de 168 horas, ofuscando o
triângulo alcançável de cerca de 490/451/405/320 com
r assumido de 10.

Reading: a rollback plan is only as good as its
decision trigger, its measured revert rate and its
route to the sites the push cannot reach.
Consequences for the plan: every rollback plan
states the assumed or measured decision delay, the
measured revert rate, the time to zero exposure and
how unreachable sites are recovered.

Leitura: um plano de rollback só é tão bom quanto
seu gatilho de decisão, sua taxa de reversão medida
e sua rota até os sítios que o envio não alcança.
Consequências para o plano: todo plano de rollback
declara o atraso de decisão assumido ou medido, a
taxa de reversão medida, o tempo até exposição zero
e como os sítios inalcançáveis são recuperados.

## Backup restore: having a copy is not being restored / Backup e restore: ter cópia não é estar restaurado

Exact arithmetic on assumed premises, not a claim
about any real dataset, link or backup system.
Suppose an assumed dataset of 100 GB must be
restored at an assumed steady rate, so moving
800 assumed Gbit takes 800,000 / rate assumed
seconds.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre conjunto de dados, enlace ou
sistema de backup reais. Supondo um conjunto
assumido de 100 GB restaurado a uma taxa assumida
constante, mover 800 Gbit assumidos leva
800.000 / taxa segundos assumidos.

| Assumed rate (Mbit/s) / Taxa assumida (Mbit/s) | Hours to restore / Horas p/ restaurar | Hours with full verification read / Horas com leitura completa de verificação |
|---:|---:|---:|
| 10 | 22.22 | 44.44 |
| 50 | 4.44 | 8.89 |
| 100 | 2.22 | 4.44 |
| 500 | 0.44 | 0.89 |

Restoring within an assumed 1 hour needs about
222 assumed Mbit/s before verification, within an
assumed 4 hours about 56. The backup interval
bounds loss the other way: with assumed backups
every 1/6/24/168 hours and failure equally likely
at any point in the interval, the newest backup
is on average 0.5/3/12/84 assumed hours old and
at worst a full interval old; at an assumed 100
updates per hour that is about 50/300/1,200/8,400
assumed updates lost on average and
100/600/2,400/16,800 at worst, so a daily assumed
backup silently accepts losing up to a day of
assumed updates. Copies help only while they fail
independently: at assumed unusable probability
p = 0.1 per copy, 1/2/3 assumed copies are all
unusable about 10%/1%/0.1% of the time, but an
assumed common-cause fraction c = 0.01 floors
that at c + (1-c)p^k, about 10.9%/1.99%/1.099%/
1.01% for 1/2/3/4 assumed copies, so the fourth
assumed copy buys almost nothing until the common
cause is removed.

Restaurar em 1 hora assumida pede cerca de
222 Mbit/s assumidos antes da verificação, em
4 horas assumidas cerca de 56. O intervalo entre
backups limita a perda pelo outro lado: com
backups assumidos a cada 1/6/24/168 horas e falha
igualmente provável em qualquer ponto do
intervalo, o backup mais novo tem em média
0,5/3/12/84 horas assumidas e no pior caso um
intervalo inteiro; com 100 atualizações assumidas
por hora são cerca de 50/300/1.200/8.400
atualizações assumidas perdidas em média e
100/600/2.400/16.800 no pior caso, logo um backup
assumido diário aceita em silêncio perder até um
dia de atualizações assumidas. Cópias só ajudam
enquanto falham independentemente: com
probabilidade assumida p = 0,1 de cópia
inutilizável, 1/2/3 cópias assumidas estão todas
inutilizáveis cerca de 10%/1%/0,1% das vezes, mas
uma fração assumida de causa comum c = 0,01 impõe
piso c + (1-c)p^k, cerca de 10,9%/1,99%/1,099%/
1,01% para 1/2/3/4 cópias assumidas, de modo que
a quarta cópia assumida quase nada compra até a
causa comum ser removida.

Reading: a backup claim is only as good as its
measured restore time, its interval and a restore
actually rehearsed. Consequences for the plan:
every backup claim states the measured restore
time, the interval and maximum accepted loss, the
number of copies and the common cause between
them, and when a restore was last rehearsed.

Leitura: uma afirmação de backup só é tão boa
quanto seu tempo de restore medido, seu intervalo
e um restore de fato ensaiado. Consequências para
o plano: toda afirmação de backup declara o tempo
de restore medido, o intervalo e a perda máxima
aceita, o número de cópias e a causa comum entre
elas, e quando um restore foi ensaiado pela
última vez.

## Credential expiry: issued together, expired together / Expiração de credenciais: emitido junto, vencido junto

Exact arithmetic on assumed premises, not a claim
about any real credential, site or renewal system.
Suppose an assumed fleet of 100 sites holds
credentials of assumed lifetime L days.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre credencial, sítio ou sistema de
renovação reais. Supondo uma frota assumida de 100
sítios com credenciais de validade assumida L dias.

| Assumed lifetime (days) / Validade assumida (dias) | Renewals per year / Renovações por ano | Staggered expiries per day / Vencimentos escalonados por dia | Same-day batch expiries / Vencimentos em lote de mesmo dia |
|---:|---:|---:|---:|
| 30 | 1,216.67 | 3.33 | 100 |
| 90 | 405.56 | 1.11 | 100 |
| 365 | 100 | 0.27 | 100 |
| 730 | 50 | 0.14 | 100 |

Keeping the assumed fleet credentialed takes
100 x 365 / L assumed renewals a year, so
shortening lifetime multiplies renewal traffic
exactly. Renewal capacity sets the minimum lead
time: renewing the whole assumed fleet takes
100/20/5 assumed days at assumed capacities of
1/5/20 renewals a day, so a same-day batch renewed
at an assumed 5 a day must start at least an
assumed 20 days before expiry or the tail expires
in the queue. Retries help only inside the window:
with assumed success probability p per assumed
daily attempt and an assumed window of W days, a
credential is still unrenewed at expiry with
probability (1-p)^W -- assumed p = 0.5 reads about
50%/12.5%/0.78%/0.0061% at assumed W of 1/3/7/14
days, assumed p = 0.9 about 10%/0.1%/0.00001% --
and because the assumed fleet is 100, those
percents are also the expected numbers of assumed
sites expired. An assumed renewal-channel outage
fraction c = 0.01 covering the whole window floors
that at c + (1-c)(1-p)^W, about 1.099% already at
assumed p = 0.9 and W = 3, so extra retries buy
almost nothing until the channel itself is
redundant.

Manter a frota assumida credenciada pede
100 × 365 / L renovações assumidas por ano, logo
encurtar a validade multiplica o tráfego de
renovação exatamente. A capacidade de renovação
fixa a antecedência mínima: renovar a frota
assumida inteira leva 100/20/5 dias assumidos com
capacidades assumidas de 1/5/20 renovações por
dia, de modo que um lote de mesmo dia renovado a
5 assumidas por dia precisa começar pelo menos
20 dias assumidos antes do vencimento ou a cauda
vence na fila. Repetições só ajudam dentro da
janela: com probabilidade assumida p de sucesso
por tentativa diária assumida e janela assumida
de W dias, uma credencial continua sem renovar no
vencimento com probabilidade (1-p)^W -- p assumido
de 0,5 lê cerca de 50%/12,5%/0,78%/0,0061% com W
assumido de 1/3/7/14 dias, p assumido de 0,9 cerca
de 10%/0,1%/0,00001% -- e, como a frota assumida
é 100, esses percentuais são também os números
esperados de sítios assumidos vencidos. Uma fração
assumida c = 0,01 de indisponibilidade do canal
de renovação cobrindo a janela inteira impõe piso
c + (1-c)(1-p)^W, cerca de 1,099% já com p
assumido de 0,9 e W de 3, de modo que repetições
extras quase nada compram até o próprio canal ser
redundante.

Reading: expiry is a scheduled fleet operation
with a cliff, a queue and a channel, not a date
in a spreadsheet. Consequences for the plan:
every credential claim states lifetime, issuance
shape (batch or staggered), renewal capacity and
lead time, measured window and success
probability, and channel redundancy.

Leitura: expiração é uma operação de frota
agendada, com precipício, fila e canal, não uma
data numa planilha. Consequências para o plano:
toda afirmação de credencial declara validade,
formato de emissão (lote ou escalonado),
capacidade de renovação e antecedência, janela e
probabilidade de sucesso medidas, e redundância
do canal.

## Revocation propagation: revoked is not yet distrusted / Propagação de revogação: revogado ainda não é desacreditado

Exact arithmetic on assumed premises, not a claim
about any real credential, site or distribution
channel. Expiry bounds a credential nobody renews;
revocation must reach every site that still trusts
a compromised one.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre credencial, sítio ou canal de
distribuição reais. A expiração limita uma
credencial que ninguém renova; a revogação precisa
chegar a todo sítio que ainda confia numa
comprometida.

| Assumed poll interval (h) / Intervalo assumido de consulta (h) | Mean delay (h) / Atraso médio (h) | Worst delay (h) / Pior atraso (h) |
|---:|---:|---:|
| 1 | 0.5 | 1 |
| 6 | 3 | 6 |
| 24 | 12 | 24 |
| 168 | 84 | 168 |

| Assumed unreachable fraction / Fração assumida inalcançável | Expected sites still trusting (of assumed 100) / Sítios esperados ainda confiando (de 100 assumidos) | At least one trusting / Pelo menos um confiando |
|---:|---:|---:|
| 0.01 | 1 | about 63.4% |
| 0.05 | 5 | about 99.4% |
| 0.10 | 10 | about 99.997% |
| 0.20 | 20 | about 100% |

If sites poll every assumed T hours and a
revocation is equally likely at any point in the
interval, mean delay is T/2 and worst case T, so a
weekly assumed poll accepts up to an assumed week
of trust in a credential already known to be bad.
The list itself is not free: at an assumed 32
bytes per entry, assumed lists of
100/1,000/10,000/100,000 entries are about
3.2/32/320/3,200 assumed kB, taking about
2.56/25.6/256/2,560 assumed seconds over an
assumed 10 kbit/s link, so deltas, not whole
lists, are the unit to budget on a slow assumed
link. Short lifetimes cap what revocation misses:
worst-case exposure is min(poll interval,
remaining lifetime), so against an assumed weekly
poll an assumed 1-day lifetime caps exposure at
24 assumed hours while assumed 7/30/90-day
lifetimes leave the full 168 assumed hours.

Se os sítios consultam a cada T horas assumidas e
uma revogação é igualmente provável em qualquer
ponto do intervalo, o atraso médio é T/2 e o pior
caso é T, logo uma consulta assumida semanal
aceita até uma semana assumida de confiança numa
credencial já sabidamente ruim. A própria lista
não é grátis: com 32 bytes assumidos por entrada,
listas assumidas de 100/1.000/10.000/100.000
entradas têm cerca de 3,2/32/320/3.200 kB
assumidos, levando cerca de 2,56/25,6/256/2.560
segundos assumidos num enlace assumido de
10 kbit/s, logo deltas, não listas inteiras, são
a unidade a orçar num enlace assumido lento.
Validades curtas limitam o que a revogação perde:
a exposição no pior caso é min(intervalo de
consulta, validade restante), de modo que, contra
uma consulta assumida semanal, uma validade
assumida de 1 dia limita a exposição a 24 horas
assumidas, enquanto validades assumidas de
7/30/90 dias deixam as 168 horas assumidas
inteiras.

Reading: revocation is a distribution operation
with a delay, an unreachable tail and a payload,
not an entry in a list. Consequences for the plan:
every revocation claim states poll or push
interval with mean and worst delay, measured
unreachable fraction and expected sites still
trusting, list/delta size against link rate, and
the lifetime cap behind it; expiry and revocation
are complements, neither replaces the other.

Leitura: revogação é uma operação de distribuição
com atraso, cauda inalcançável e carga, não uma
entrada numa lista. Consequências para o plano:
toda afirmação de revogação declara intervalo de
consulta ou empurrão com atraso médio e pior caso,
fração inalcançável medida e sítios esperados
ainda confiando, tamanho de lista/delta contra a
taxa do enlace, e o teto de validade atrás dela;
expiração e revogação são complementos, nenhuma
substitui a outra.

## Shared-key blast radius: one site, whole group / Raio de impacto de chave compartilhada: um sítio, o grupo inteiro

Exact arithmetic on assumed premises, not a claim
about any real key, site or compromise rate.
Expiry and revocation bound a credential in time;
sharing decides how much of the fleet one
compromise reaches in space.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre chave, sítio ou taxa de
comprometimento reais. Expiração e revogação
limitam uma credencial no tempo; o
compartilhamento decide quanto da frota um
comprometimento alcança no espaço.

| Assumed group size sharing one key / Tamanho assumido do grupo que divide uma chave | Expected sites exposed (assumed fleet 100, assumed p = 0.01/site-year) / Sítios expostos esperados (frota assumida de 100, p assumido de 0,01/sítio-ano) | Conditional blast (sites) / Impacto condicional (sítios) | Rekey days at assumed 5 sites/day / Dias de troca a 5 sítios/dia assumidos |
|---:|---:|---:|---:|
| 1 | about 1.0 | 1 | 0.2 |
| 5 | about 4.90 | 5 | 1 |
| 10 | about 9.56 | 10 | 2 |
| 25 | about 22.22 | 25 | 5 |
| 100 | about 63.40 | 100 | 20 |

| Assumed compromise probability per site-year / Probabilidade assumida de comprometimento por sítio-ano | Expected sites exposed at assumed group of 10 / Sítios expostos esperados em grupo assumido de 10 | At least one site compromised / Pelo menos um sítio comprometido |
|---:|---:|---:|
| 0.001 | about 1.00 | about 9.5% |
| 0.01 | about 9.56 | about 63.4% |
| 0.05 | about 40.13 | about 99.4% |

If an assumed group of g sites shares one key and
each site is compromised independently with
assumed probability p per assumed year, a site is
exposed whenever any member of its group is, with
probability 1-(1-p)^g, so sharing multiplies the
expected damage of the same compromise rate.
Grouping does not change the chance that something
happens -- at least one site is compromised with
probability 1-(1-p)^100, about 63.4% at assumed
p = 0.01, whatever the group size -- it only
decides whether that event costs one site or the
fleet. Recovery is work, not a switch: rekeying
the group at an assumed capacity of 5 sites per
day takes about 0.2/1/2/5/20 assumed days for
assumed group sizes of 1/5/10/25/100, during which
the old key must be treated as hostile.

Se um grupo assumido de g sítios divide uma chave
e cada sítio é comprometido independentemente com
probabilidade assumida p por ano assumido, um
sítio fica exposto quando qualquer membro do
grupo é comprometido, com probabilidade
1-(1-p)^g, logo compartilhar multiplica o dano
esperado da mesma taxa de comprometimento.
Agrupar não muda a chance de algo acontecer --
pelo menos um sítio é comprometido com
probabilidade 1-(1-p)^100, cerca de 63,4% com p
assumido de 0,01, qualquer que seja o grupo --,
só decide se o evento custa um sítio ou a frota.
Recuperação é trabalho, não interruptor: trocar a
chave do grupo a uma capacidade assumida de 5
sítios por dia leva cerca de 0,2/1/2/5/20 dias
assumidos para grupos assumidos de 1/5/10/25/100,
período em que a chave antiga deve ser tratada
como hostil.

Reading: a shared key converts a per-site risk
into a group risk and a fleet rekey. Consequences
for the plan: every key claim states the size of
the group sharing it, assumed or measured per-site
compromise probability, expected exposed sites and
conditional blast, and rekey capacity and time;
per-site keys are the default, and sharing only
with a declared blast budget.

Leitura: uma chave compartilhada converte um
risco por sítio em risco de grupo e troca de
chave de frota. Consequências para o plano: toda
afirmação de chave declara tamanho do grupo que a
divide, probabilidade de comprometimento por sítio
assumida ou medida, sítios expostos esperados e
impacto condicional, e capacidade e prazo de troca
de chave; chave por sítio é o padrão, e
compartilhamento só com orçamento de impacto
declarado.

## Audit-log anchoring: hash chain alone proves little / Ancoragem de log de auditoria: cadeia de hashes sozinha prova pouco

Exact arithmetic on assumed premises, not a claim
about any real log, record rate or witness. A
hash-chained log held only by its operator can be
rewritten whole, chain and all; it becomes
tamper-evident only when its head is anchored
outside the operator's control.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre log, taxa de registros ou
testemunha reais. Um log encadeado por hashes
guardado só pelo operador pode ser reescrito
inteiro, cadeia incluída; ele só vira evidência
de adulteração quando a cabeça é ancorada fora do
controle do operador.

| Assumed anchor interval (hours) / Intervalo assumido de ancoragem (horas) | Max records rewritable (assumed 10,000/day) / Máximo de registros reescrevíveis (10.000/dia assumidos) | Expected records rewritable / Registros reescrevíveis esperados | Expected hours to detection (assumed verification every 24 h) / Horas esperadas até a detecção (verificação assumida a cada 24 h) | Max hours to detection / Máximo de horas até a detecção |
|---:|---:|---:|---:|---:|
| 1 | about 417 | about 208 | about 12.5 | 25 |
| 6 | 2,500 | 1,250 | about 15 | 30 |
| 24 | 10,000 | 5,000 | about 24 | 48 |
| 168 | 70,000 | 35,000 | about 96 | 192 |

| Assumed missed-anchor probability / Probabilidade assumida de ancoragem perdida | Expected hours between successful anchors (assumed 24 h interval) / Horas esperadas entre ancoragens bem-sucedidas (intervalo assumido de 24 h) | Gap of at least two intervals / Lacuna de pelo menos dois intervalos | Gap of at least three intervals / Lacuna de pelo menos três intervalos |
|---:|---:|---:|---:|
| 0 | 24 | 0% | 0% |
| 0.01 | about 24.24 | about 1% | about 0.01% |
| 0.1 | about 26.67 | about 10% | about 1% |
| 0.5 | 48 | about 50% | about 25% |

| Assumed independent witnesses / Testemunhas independentes assumidas | At least one retains the original (assumed failure 0.1 each) / Pelo menos uma guarda o original (falha assumida de 0,1 cada) |
|---:|---:|
| 1 | about 90% |
| 2 | about 99% |
| 3 | about 99.9% |
| 5 | about 99.999% |

Anchoring is not detection: verification lag adds
on top of anchor lag, missed anchors stretch the
rewritable window geometrically, and witnesses
under the same control are one witness.

Ancorar não é detectar: o atraso de verificação
soma ao atraso de ancoragem, ancoragens perdidas
esticam a janela reescrevível geometricamente, e
testemunhas sob o mesmo controle são uma
testemunha só.

Reading: tamper evidence lives in the anchor, not
the chain. Consequences for the plan: every
tamper-evident log claim states anchor interval,
records in the rewritable window, missed-anchor
handling, witness count and independence, and
verification cadence; without an external anchor,
"hash-chained" is a format, not evidence.

Leitura: a evidência de adulteração mora na
ancoragem, não na cadeia. Consequências para o
plano: toda afirmação de log à prova de
adulteração declara intervalo de ancoragem,
registros na janela reescrevível, tratamento de
ancoragem perdida, número e independência das
testemunhas e cadência de verificação; sem
ancoragem externa, "encadeado por hashes" é
formato, não evidência.

## Threshold quorum: safety and availability trade off / Quórum de limiar: segurança e disponibilidade se trocam

Exact binomial arithmetic on assumed premises, not
a claim about any real holder, ceremony or key.
Splitting authority m-of-n means an attacker must
compromise m holders, but legitimate action also
needs m holders reachable: raising m buys safety
with availability, exactly.

Aritmética binomial exata sobre premissas
assumidas, sem afirmar nada sobre detentor,
cerimônia ou chave reais. Dividir autoridade m-de-n
significa que um atacante precisa comprometer m
detentores, mas a ação legítima também precisa de m
detentores alcançáveis: subir m compra segurança
com disponibilidade, exatamente.

| Assumed quorum / Quórum assumido | Quorum available (assumed holder availability 0.9) / Quórum disponível (disponibilidade assumida de detentor 0,9) | Attacker reaches quorum (assumed compromise 0.05 each) / Atacante alcança o quórum (comprometimento assumido de 0,05 cada) | Expected hours to assemble (assumed mean response 1 h) / Horas esperadas para reunir (resposta média assumida de 1 h) |
|---:|---:|---:|---:|
| 2-of-3 / 2-de-3 | about 97.2% | about 0.725% | about 0.83 |
| 2-of-5 / 2-de-5 | about 99.954% | about 2.259% | about 0.45 |
| 3-of-5 / 3-de-5 | about 99.144% | about 0.116% | about 0.78 |
| 4-of-5 / 4-de-5 | about 91.854% | about 0.003% | about 1.28 |
| 5-of-5 / 5-de-5 | about 59.049% | about 0.00003% | about 2.28 |
| 4-of-7 / 4-de-7 | about 99.727% | about 0.019% | about 0.76 |

More holders at a similar fraction help both
sides: assumed 4-of-7 beats assumed 3-of-5 on
availability and attacker reach at once.
Unanimity is a denial-of-service against oneself.

Mais detentores em fração parecida ajudam os dois
lados: 4-de-7 assumido vence 3-de-5 assumido em
disponibilidade e alcance do atacante ao mesmo
tempo. Unanimidade é negação de serviço contra si
mesmo.

Independence is the load-bearing premise: an
assumed common-cause compromise of 0.01 floors
attacker reach for assumed 3-of-5 near about
1.115 percent whatever m is, and an assumed common
outage of 0.01 caps its availability near about
98.153 percent.

Independência é a premissa que sustenta tudo:
comprometimento de causa comum assumido de 0,01
põe piso no alcance do atacante do 3-de-5 assumido
perto de cerca de 1,115% qualquer que seja m, e
indisponibilidade comum assumida de 0,01 limita
sua disponibilidade perto de cerca de 98,153%.

Reading: a threshold is two tails, not one.
Consequences for the plan: every quorum claim
states m and n, assumed or measured holder
availability and compromise probability, both
tails, expected assembly time, and holder
independence; emergency authority needs a
response-time budget, not only a threshold.

Leitura: limiar são duas caudas, não uma.
Consequências para o plano: toda afirmação de
quórum declara m e n, disponibilidade e
probabilidade de comprometimento de detentor
assumidas ou medidas, as duas caudas, tempo
esperado de reunião e independência dos
detentores; autoridade de emergência pede
orçamento de tempo de resposta, não só limiar.

## Delayed action: a time-lock buys a veto window / Ação atrasada: uma trava temporal compra uma janela de veto

Exact exponential arithmetic on assumed premises,
not a claim about any real operation, alert or
authority. A sensitive action that only takes
effect after an assumed delay D gives defenders D
hours to notice and veto it, but legitimate
emergency action pays the same D.

Aritmética exponencial exata sobre premissas
assumidas, sem afirmar nada sobre operação, alerta
ou autoridade reais. Uma ação sensível que só
produz efeito após um atraso assumido D dá aos
defensores D horas para perceber e vetar, mas a
ação legítima de emergência paga o mesmo D.

| Assumed delay (h) / Atraso assumido (h) | Detected before effect (assumed detection mean 2 h) / Detectado antes do efeito (média de detecção assumida de 2 h) | Blocked (assumed veto success 0.9) / Bloqueado (sucesso de veto assumido de 0,9) | Emergency still in time (assumed deadline mean 6 h) / Emergência ainda dentro do prazo (média de prazo assumida de 6 h) | Expected serial attacker calendar (h) / Calendário serial esperado do atacante (h) |
|---:|---:|---:|---:|---:|
| 0 | about 0% | about 0% | about 100% | about 0 |
| 1 | about 39.347% | about 35.412% | about 84.648% | about 1.55 |
| 4 | about 86.466% | about 77.820% | about 51.342% | about 18.034 |
| 12 | about 99.752% | about 89.777% | about 13.534% | about 117.38 |
| 24 | about 99.999% | about 89.999% | about 1.832% | about 239.987 |
| 72 | about 100% | about 90% | about 0.001% | about 720 |

Detection is not blocking: the blocked share caps
at the assumed veto success, leaving a floor near
10 percent that no delay removes. A day-long lock
is a near-certain miss for the assumed emergency
class. At an assumed 24-hour delay, assumed
detection means of 0.5/2/8/24 hours block about
90/90/85.519/56.891 percent: alerting quality is
bought before delay length.

Detectar não é bloquear: a parcela bloqueada
limita-se ao sucesso de veto assumido, deixando um
piso perto de 10% que nenhum atraso remove. Uma
trava de um dia é perda quase certa para a classe
de emergência assumida. Com atraso assumido de 24
horas, médias de detecção assumidas de 0,5/2/8/24
horas bloqueiam cerca de 90/90/85,519/56,891%:
compra-se qualidade de alerta antes de comprimento
de atraso.

Reading: a time-lock is a veto window, not a wall.
Consequences for the plan: every delayed-action
claim states delay by action class, assumed or
measured detection mean and veto success, blocked
share and its floor, emergency in-time share by
class, pending-action serialisation, and the
break-glass path; the pending action must be
visible, alerted and vetoable, or the lock is only
latency.

Leitura: trava temporal é janela de veto, não
muro. Consequências para o plano: toda afirmação
de ação atrasada declara atraso por classe de
ação, média de detecção e sucesso de veto
assumidos ou medidos, parcela bloqueada e seu
piso, parcela de emergência dentro do prazo por
classe, serialização das ações pendentes e o
caminho de emergência; a ação pendente precisa ser
visível, alertada e vetável, ou a trava é só
latência.

## Break-glass path: the exception is also the attack path / Caminho de emergência: a exceção é também a via de ataque

Exact arithmetic on assumed premises, not a claim
about any real operation, authority or incident. A
time-lock blocking an assumed 90 percent of
sensitive-action attacks is worth only as much as
the emergency path that skips it.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre operação, autoridade ou
incidente reais. Uma trava temporal que bloqueia
uma parcela assumida de 90% dos ataques a ações
sensíveis só vale até o caminho de emergência que
a pula.

| Assumed attacker invocation probability / Probabilidade assumida de invocação pelo atacante | Attacker success without reversal / Sucesso do atacante sem reversão | Attacker success with assumed review reversal 76% / Sucesso do atacante com reversão assumida de revisão de 76% |
|---:|---:|---:|
| 0 | about 10% | about 10% |
| 0.01 | about 10.9% | about 10.14% |
| 0.05 | about 14.5% | about 10.7% |
| 0.10 | about 19% | about 11.4% |
| 0.25 | about 32.5% | about 13.5% |
| 0.50 | about 55% | about 17% |
| 1 | about 100% | about 24% |

An assumed invocation chance near 11.1 percent
already doubles attacker success without reversal;
with assumed review detection 0.95 and reversal
0.8 given detection, doubling needs assumed
invocation near 71.4 percent -- but reversal only
helps for reversible actions. Assumed path
availability 0.99 lifts emergency in-time share
from an assumed 1.832 percent to about 50.416/
89.283/98.028 percent at assumed legitimate
invocation 0.5/0.9/0.99. At an assumed misuse
hazard of 0.01 per hour, grants valid for an
assumed 1/4/12/24/72 hours are misused with
probability about 0.995/3.921/11.308/21.337/
51.325 percent. Exposure before reversal is about
400/100/40/4 site-hours at assumed scope shares of
1/0.25/0.10/0.01 (assumed fleet 100, assumed review
plus reversal 4 hours), and routing an assumed
1/5/10/25/50 percent of an assumed 100 sensitive
actions a year through break-glass loads review
with about 1/5/10/25/50 reviews a year.

Uma chance assumida de invocação perto de 11,1% já
dobra o sucesso do atacante sem reversão; com
detecção assumida de 0,95 na revisão e reversão
assumida de 0,8 dada a detecção, dobrar pede
invocação assumida perto de 71,4% -- mas reversão
só ajuda em ação reversível. Disponibilidade
assumida de 0,99 eleva a emergência dentro do prazo
de cerca de 1,832% assumidos para cerca de
50,416/89,283/98,028% com invocação legítima
assumida de 0,5/0,9/0,99. Com risco assumido de mau
uso de 0,01 por hora, concessões válidas por
1/4/12/24/72 horas assumidas são mal usadas com
probabilidade de cerca de 0,995/3,921/11,308/
21,337/51,325%. Exposição antes da reversão é de
cerca de 400/100/40/4 sítio-horas com escopo
assumido de 1/0,25/0,10/0,01 (frota assumida de
100, revisão mais reversão assumidas de 4 horas), e
rotear 1/5/10/25/50% assumidos de 100 ações
sensíveis assumidas por ano pelo caminho carrega a
revisão com cerca de 1/5/10/25/50 revisões por ano.

Reading: an exception without review is a second
door. Consequences for the plan: every break-glass
claim states who may invoke and with what assumed
or measured probability an attacker could, review
detection and reversal and which actions are
irreversible, grant expiry and scope, exposure
before reversal, and routed share against review
capacity.

Leitura: exceção sem revisão é uma segunda porta.
Consequências para o plano: toda afirmação de
caminho de emergência declara quem pode invocar e
com que probabilidade assumida ou medida um
atacante invocaria, detecção e reversão da revisão
e quais ações são irreversíveis, validade e escopo
da concessão, exposição antes da reversão e parcela
roteada contra capacidade de revisão.

## Audit sampling: a clean sample only bounds / Amostragem de auditoria: amostra limpa só limita

Exact hypergeometric arithmetic on assumed premises,
not a claim about any real records, sites or defect
rate. Sampling n of an assumed population of 1,000
containing K defective records finds at least one
with probability 1 - C(1000-K, n)/C(1000, n).

Aritmética hipergeométrica exata sobre premissas
assumidas, sem afirmar nada sobre registros, sítios
ou taxa de defeito reais. Amostrar n de uma
população assumida de 1.000 contendo K registros
defeituosos encontra pelo menos um com
probabilidade 1 - C(1000-K, n)/C(1000, n).

| Assumed defective K of 1,000 / K defeituoso assumido de 1.000 | Sample 10 / Amostra 10 | Sample 30 / Amostra 30 | Sample 60 / Amostra 60 | Sample 100 / Amostra 100 | Sample 300 / Amostra 300 |
|---:|---:|---:|---:|---:|---:|
| 1 | about 1% | about 3% | about 6% | about 10% | about 30% |
| 5 | about 4.911% | about 14.153% | about 26.657% | about 41.017% | about 83.265% |
| 10 | about 9.603% | about 26.361% | about 46.294% | about 65.307% | about 97.230% |
| 50 | about 40.269% | about 79.032% | about 95.819% | about 99.552% | about 100% |
| 100 | about 65.307% | about 95.965% | about 99.854% | about 100% | about 100% |

95 percent detection needs an assumed sample near
2,995/598/299/59/29 at assumed defect rates of
0.1/0.5/1/5/10 percent (binomial form); a single
assumed defect in 1,000 needs auditing 950 for
95 percent detection. Zero found in an assumed
sample of 30/60/100/300 still allows a defect rate
up to about 9.503/4.870/2.951/0.994 percent at
95 percent confidence. A sample the audited side
can foresee or clean in advance detects toward
zero whatever its size.

Detectar com 95% pede amostra assumida perto de
2.995/598/299/59/29 com taxas de defeito assumidas
de 0,1/0,5/1/5/10% (forma binomial); um único
defeito assumido em 1.000 pede auditar 950 para
detectar com 95%. Zero encontrado em amostra
assumida de 30/60/100/300 ainda permite taxa de
defeito até cerca de 9,503/4,870/2,951/0,994% com
95% de confiança. Amostra que o lado auditado pode
prever ou limpar antes detecta perto de zero
qualquer que seja o tamanho.

Reading: a clean small sample is a bound, not
proof. Consequences for the plan: every audit claim
states population and frame, sample size against
the rarest defect rate it must catch, detection
probability at that rate, the zero-found upper
bound, and how the draw was kept unpredictable.

Leitura: amostra pequena limpa é limite, não prova.
Consequências para o plano: toda afirmação de
auditoria declara população e cadastro, tamanho da
amostra contra a menor taxa de defeito que precisa
pegar, probabilidade de detecção nessa taxa,
limite superior do zero encontrado e como o
sorteio foi mantido imprevisível.

## Segregation of duties: maker-checker is a team-size claim / Segregação de funções: quem faz e quem confere é afirmação sobre tamanho de equipe

Exact arithmetic on assumed premises, not a claim
about any real team or dishonesty rate. Maker and
checker drawn independently from an assumed team
of N coincide with probability 1/N; enforced
distinctness moves the risk to colluding pairs.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre equipe ou taxa de desonestidade
reais. Quem faz e quem confere sorteados
independentemente de equipe assumida de N coincidem
com probabilidade 1/N; distinção imposta move o
risco para pares em conluio.

| Assumed team N / Equipe assumida N | Self-approval if drawn independently / Autoaprovação se sorteio independente | Pairs C(N, 2) / Pares C(N, 2) | At least two dishonest, assumed p = 1% / Pelo menos dois desonestos, p assumido de 1% | At least two dishonest, assumed p = 5% / Pelo menos dois desonestos, p assumido de 5% | No eligible checker, assumed 20% unavailable / Sem conferente elegível, 20% de indisponibilidade assumida |
|---:|---:|---:|---:|---:|---:|
| 2 | about 50% | 1 | about 0.010% | about 0.250% | about 20% |
| 3 | about 33.333% | 3 | about 0.030% | about 0.725% | about 4% |
| 5 | about 20% | 10 | about 0.098% | about 2.259% | about 0.16% |
| 10 | about 10% | 45 | about 0.427% | about 8.614% | about 0.000051% |
| 20 | about 5% | 190 | about 1.686% | about 26.416% | about 0% |
| 50 | about 2% | 1,225 | about 8.944% | about 72.057% | about 0% |

A checker the maker can choose is self-approval
by proxy at 100 percent. Random assignment among
the other N-1 members gives a specific colluding
partner probability 1/(N-1) per action, expected
wait N-1 actions; over an assumed 50 actions the
pair meets with probability about 99.723 percent
at assumed N = 10 and about 93.302 percent at
assumed N = 20. Rotation makes pairing
unchoosable, never impossible; fixed pairs hand
a colluding pair every action.

Conferente que quem faz pode escolher é
autoaprovação por procuração a 100%. Atribuição
aleatória entre os outros N-1 membros dá
probabilidade 1/(N-1) por ação a um parceiro
específico de conluio, espera esperada de N-1
ações; em 50 ações assumidas o par se encontra
com probabilidade de cerca de 99,723% com N
assumido de 10 e cerca de 93,302% com N assumido
de 20. Rotação torna o pareamento inescolhível,
nunca impossível; pares fixos entregam toda ação
a um par em conluio.

Reading: team size trades self-approval and
no-checker pressure against colluding-pair
assembly; it is not a monotonic safety dial.
Consequences for the plan: distinctness enforced
by the system, checker assigned randomly and
never chosen by the maker, pair-frequency
monitoring, and minimum team size set by the
tolerable no-eligible-checker rate.

Leitura: tamanho de equipe troca autoaprovação e
pressão de sem-conferente por montagem de par em
conluio; não é botão de segurança monotônico.
Consequências para o plano: distinção imposta
pelo sistema, conferente atribuído aleatoriamente
e nunca escolhido por quem faz, monitoramento de
frequência de pares e tamanho mínimo de equipe
definido pela taxa tolerável de
sem-conferente-elegível.

## Mandatory leave and rotation: absence is a detector / Férias obrigatórias e rotação: ausência é detector

Exact arithmetic on assumed premises, not a claim
about any real person or scheme. A scheme needing
intervention every assumed I days is exposed only
if an intervention falls in a continuous absence
block of assumed L days: probability min(1, L/I).

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre pessoa ou esquema reais.
Esquema que precisa de intervenção a cada I dias
assumidos só se expõe se uma intervenção cair num
bloco contínuo de ausência de L dias assumidos:
probabilidade min(1, L/I).

| Assumed block / Bloco assumido | Interval 7 d / Intervalo 7 d | Interval 14 d / Intervalo 14 d | Interval 30 d / Intervalo 30 d | Interval 90 d / Intervalo 90 d |
|---:|---:|---:|---:|---:|
| 5 days / dias | about 71.429% | about 35.714% | about 16.667% | about 5.556% |
| 10 days / dias | about 100% | about 71.429% | about 33.333% | about 11.111% |
| 14 days / dias | about 100% | about 100% | about 46.667% | about 15.556% |
| 21 days / dias | about 100% | about 100% | about 70% | about 23.333% |
| 30 days / dias | about 100% | about 100% | about 100% | about 33.333% |

Splitting an assumed 20 days against an assumed
30-day interval: about 66.667 percent in one
block, about 55.556/51.775/49.839/49.238 percent
in 2/4/10/20 blocks, toward a 48.658 percent
limit. Detection at assumed substitute rates
0.5/0.8/0.95 (14-day block, 30-day interval):
about 23.333/37.333/44.333 percent. Retained
remote access a multiplies exposure by (1-a):
assumed a = 0.9 cuts about 46.667 to about
4.667 percent. Rotation every assumed 12/24/60
months lets a scheme survive past an assumed
12 months with about 0/50/80 percent probability.

Fragmentar 20 dias assumidos contra intervalo
assumido de 30 dias: cerca de 66,667% em um
bloco, cerca de 55,556/51,775/49,839/49,238% em
2/4/10/20 blocos, rumo ao limite de 48,658%.
Detecção com taxas do substituto assumidas de
0,5/0,8/0,95 (bloco de 14 dias, intervalo de
30 dias): cerca de 23,333/37,333/44,333%.
Acesso remoto mantido a multiplica a exposição
por (1-a): a assumido de 0,9 corta cerca de
46,667% para cerca de 4,667%. Rotação a cada
12/24/60 meses assumidos deixa um esquema
sobreviver além de 12 meses assumidos com cerca
de 0/50/80% de probabilidade.

Reading: block length against intervention
interval is the claim; scattered days and live
credentials void it, and pausable schemes escape
at any length. Consequences for the plan:
continuous block, sized interval, competent
substitute doing the work, access suspended,
declared rotation period.

Leitura: comprimento do bloco contra intervalo
de intervenção é a afirmação; dias espalhados e
credenciais vivas a anulam, e esquemas pausáveis
escapam com qualquer comprimento. Consequências
para o plano: bloco contínuo, intervalo
dimensionado, substituto competente fazendo o
trabalho, acesso suspenso, período de rotação
declarado.

## Anonymous reporting: the anonymity set / Denúncia anônima: o conjunto de anonimato

Exact arithmetic on assumed premises, not a claim
about any real workplace. A report about a fact
known to an assumed k people hides its author only
among those k: a random guess succeeds with
probability 1/k.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre local de trabalho real. Relato
sobre fato conhecido por k pessoas assumidas só
esconde o autor entre essas k: um chute aleatório
acerta com probabilidade 1/k.

| Assumed knowers / Conhecedores assumidos | Random guess / Chute aleatório | Entropy bits / Entropia em bits |
|---:|---:|---:|
| 2 | about 50% | about 1 |
| 3 | about 33.333% | about 1.585 |
| 5 | about 20% | about 2.322 |
| 10 | about 10% | about 3.322 |
| 20 | about 5% | about 4.322 |
| 50 | about 2% | about 5.644 |

Each assumed binary distinguishing detail halves
the expected set: an assumed 20 knowers fall to
20/10/5/2.5/1.25 at 0/1/2/3/4 assumed details,
guess about 5/10/20/40/80 percent. A subset of an
assumed half/quarter/tenth leaves 10/5/2
candidates. Intersecting reports from an assumed
50 knowers leave 25/12.5/6.25/3.125 candidates at
1/2/3/4 reports. Pooling an assumed 1/2/4/10/20
units of 5 knowers gives sets of 5/10/20/50/100,
guess about 20/10/5/2/1 percent, at an expected
first-reporter wait of 0/2/4.5/9.5 months for a
batch of 1/5/10/20 at an assumed 2 pooled reports
a month.

Cada detalhe binário distintivo assumido corta o
conjunto esperado pela metade: 20 conhecedores
assumidos caem para 20/10/5/2,5/1,25 com
0/1/2/3/4 detalhes assumidos, chute de cerca de
5/10/20/40/80%. Subconjunto de metade/quarto/
décimo assumidos deixa 10/5/2 candidatos. Relatos
que se intersectam, de 50 conhecedores assumidos,
deixam 25/12,5/6,25/3,125 candidatos com 1/2/3/4
relatos. Agrupar 1/2/4/10/20 unidades assumidas
de 5 conhecedores dá conjuntos de 5/10/20/50/100,
chute de cerca de 20/10/5/2/1%, com espera média
de quem relata primeiro de 0/2/4,5/9,5 meses por
lote de 1/5/10/20, a 2 relatos agrupados
assumidos por mês.

Reading: anonymity is a set size minus details,
subsets, intersections and metadata; a small site
can promise confidentiality and anti-retaliation
protection, not anonymity. Consequences for the
plan: declared knowers, detail budget with
redaction/paraphrase, subset handling, repeat-
report handling, pooling delay, no identity
metadata, and a promise the arithmetic supports.

Leitura: anonimato é tamanho de conjunto menos
detalhes, subconjuntos, interseções e metadado;
sítio pequeno pode prometer confidencialidade e
proteção contra retaliação, não anonimato.
Consequências para o plano: conhecedores
declarados, orçamento de detalhes com
redação/paráfrase, tratamento de subconjuntos e
de relatos repetidos, atraso do agrupamento, sem
metadado de identidade e promessa que a
aritmética sustenta.

## Cooling-off: knowledge decays, the favour does not / Quarentena pós-emprego: conhecimento decai, o favor não

Exact arithmetic on assumed premises, not a claim
about any real person, employer or rule. Insider
knowledge is modelled as decaying with an assumed
half-life; the benefit granted before exit is not.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre pessoa, empregador ou regra
real. Conhecimento interno é modelado decaindo
com meia-vida assumida; o benefício concedido
antes da saída, não.

| Assumed half-life / Meia-vida assumida | Remaining at 6/12/24/36 months / Restante aos 6/12/24/36 meses |
|---:|---:|
| 3 months / meses | about 25 / 6.25 / 0.391 / 0.024% |
| 6 months / meses | about 50 / 25 / 6.25 / 1.5625% |
| 12 months / meses | about 70.711 / 50 / 25 / 12.5% |

Reaching an assumed ceiling of 25/10/5/1 percent
remaining takes about 12/19.93/25.93/39.86 months
at the assumed 6-month half-life and about
24/39.86/51.86/79.73 months at the assumed
12-month one. A decision awarding an assumed
60-month contract still has 90/80/60 percent of
its term left after an assumed 6/12/24 months of
cooling-off. With an assumed per-decision
conflict probability of 1 percent, at least one
conflicted decision among an assumed
20/50/100/200 decisions has chance about
18.209/39.499/63.397/86.602 percent; at an
assumed 5 percent, about 64.151/92.306/99.408/
99.996 percent. A ban covering an assumed
50/80/95/100 percent of routes to the same
beneficiary leaves residual routes of 50/20/5/0
percent, and combined with the assumed 25 percent
knowledge remaining at 12 months (assumed 6-month
half-life) a combined residual of about
12.5/5/1.25/0 percent.

Chegar a teto assumido de 25/10/5/1% restante
leva cerca de 12/19,93/25,93/39,86 meses com a
meia-vida assumida de 6 meses e cerca de
24/39,86/51,86/79,73 meses com a assumida de 12
meses. Decisão que concede contrato assumido de
60 meses ainda tem 90/80/60% do prazo restante
após 6/12/24 meses assumidos de quarentena. Com
probabilidade assumida de conflito de 1% por
decisão, pelo menos uma decisão conflitante entre
20/50/100/200 decisões assumidas tem chance de
cerca de 18,209/39,499/63,397/86,602%; com 5%
assumidos, cerca de 64,151/92,306/99,408/99,996%.
Proibição cobrindo 50/80/95/100% assumidos das
rotas ao mesmo beneficiário deixa rotas residuais
de 50/20/5/0%, e combinada com os 25% assumidos
de conhecimento restantes aos 12 meses (meia-vida
assumida de 6 meses) resíduo combinado de cerca
de 12,5/5/1,25/0%.

Reading: duration without a declared half-life
and ceiling is unjudgeable, waiting does not
ungrant a long-lived benefit, pre-exit exposure
compounds to near-certainty for busy roles, and
a consultancy hole can outweigh extra months.
Consequences for the plan: declared half-life by
role class, remaining-knowledge ceiling, recusal
and negotiation disclosure with decision review,
pre-exit exposure, route scope covered, both
directions of the door.

Leitura: duração sem meia-vida e teto declarados
é injulgável, espera não desconcede benefício
longevo, exposição pré-saída compõe até quase
certeza em cargos movimentados e buraco de
consultoria pode pesar mais que meses extras.
Consequências para o plano: meia-vida declarada
por classe de cargo, teto de conhecimento
restante, impedimento e divulgação de negociação
com revisão de decisões, exposição pré-saída,
escopo de rotas coberto, os dois sentidos da
porta.

## Single-bid procurement: competition is effective bidders / Licitação de um só licitante: concorrência é licitante efetivo

Exact arithmetic on assumed premises, not a claim
about any real tender, supplier or price. Bids are
modelled as independent draws uniform over an
assumed 0-100 percent-of-ceiling range.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre licitação, fornecedor ou preço
real. Propostas são modeladas como sorteios
independentes uniformes sobre faixa assumida de
0-100% do teto.

| Assumed effective bidders / Licitantes efetivos assumidos | Expected lowest bid / Menor proposta esperada |
|---:|---:|
| 1 | about / cerca de 50% |
| 2 | about / cerca de 33.333% |
| 3 | about / cerca de 25% |
| 5 | about / cerca de 16.667% |
| 10 | about / cerca de 9.091% |
| 20 | about / cerca de 4.762% |

The lowest bid exceeds an assumed 30 percent of
the range with chance 70/49/34.3/16.807/2.825
percent at assumed 1/2/3/5/10 bidders, and an
assumed 50 percent with chance 50/25/12.5/3.125/
0.098 percent. Zero or one bid arrives with chance
about 73.728/37.581/6.918 percent at assumed
participation 0.2 for an assumed 5/10/20 invited,
about 52.822/14.931/0.764 percent at assumed 0.3
and about 18.75/1.074/0.002 percent at assumed
0.5. Excluding an assumed 0/50/80/90/95 percent
of an assumed pool of 20 leaves an assumed 20/10/
4/2/1 eligible and raises the expected lowest bid
from about 4.762 to 9.091/20/33.333/50 percent.
In an assumed field of 10, a ring of an assumed
2/5/8/10 acting as one raises the expected lowest
bid by about 10/57.143/175/450 percent. An
expected lowest bid at or below an assumed 25/20/
10/5 percent needs at least an assumed 3/4/9/19
effective bidders.

A menor proposta supera 30% assumidos da faixa
com chance de 70/49/34,3/16,807/2,825% com 1/2/3/
5/10 licitantes assumidos, e 50% assumidos com
chance de 50/25/12,5/3,125/0,098%. Zero ou uma
proposta chega com chance de cerca de 73,728/
37,581/6,918% com participação assumida de 0,2
para 5/10/20 convidados assumidos, cerca de
52,822/14,931/0,764% com 0,3 assumidos e cerca de
18,75/1,074/0,002% com 0,5 assumidos. Excluir 0/
50/80/90/95% assumidos de universo assumido de 20
deixa 20/10/4/2/1 elegíveis assumidos e eleva a
menor proposta esperada de cerca de 4,762 para
9,091/20/33,333/50%. Em campo assumido de 10,
grupo de 2/5/8/10 assumidos agindo como um eleva
a menor proposta esperada em cerca de 10/57,143/
175/450%. Menor proposta esperada em até 25/20/
10/5% assumidos exige pelo menos 3/4/9/19
licitantes efetivos assumidos.

Reading: invited is not bidding, expected bidders
hide the zero-or-one tail, a tailored specification
prices itself in eligible suppliers removed, and a
ring makes many envelopes one bid. Consequences
for the plan: declared invited and eligible counts,
participation with its tail, effective bidders
after common ownership and ring indicators, and a
single-bid fallback triggered before award.

Leitura: convidado não é licitante, licitantes
esperados escondem a cauda de zero-ou-um,
especificação direcionada se precifica em
fornecedores elegíveis removidos e conluio faz de
muitos envelopes uma só proposta. Consequências
para o plano: convidados e elegíveis declarados,
participação com sua cauda, licitantes efetivos
após propriedade comum e indicadores de conluio e
contingência de proposta única acionada antes da
adjudicação.

## Contract amendments: the cap base is the control / Aditivos contratuais: a base do teto é o controle

Exact arithmetic on assumed premises, not a claim
about any real contract, supplier or amendment
rule.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, fornecedor ou regra
de aditivo real.

| Assumed amendments of 10% of current / Aditivos assumidos de 10% do vigente | Cumulative % of original, compounded / % acumulado do original, composto | Same, measured on original / Idem, medido sobre o original |
|---:|---:|---:|
| 1 | about / cerca de 10% | about / cerca de 10% |
| 2 | about / cerca de 21% | about / cerca de 20% |
| 3 | about / cerca de 33.1% | about / cerca de 30% |
| 4 | about / cerca de 46.41% | about / cerca de 40% |
| 6 | about / cerca de 77.156% | about / cerca de 60% |
| 10 | about / cerca de 159.374% | about / cerca de 100% |

A cap on the original bounds the total at 110/
125/150/200 percent for assumed caps of 10/25/
50/100 percent. Assumed 25 percent amendments
compound to about 25/56.25/95.312/144.141/
281.47/831.323 percent of the original at an
assumed 1/2/3/4/6/10 amendments. Exceeding an
assumed 25/50/100 percent cap takes only an
assumed 5/9/15 amendments of an assumed 5 percent
of current, or 3/5/8 of an assumed 10 percent.
A bid an assumed 10/20/30/40 percent below an
assumed honest price of 100 needs an amendment of
about 11.111/25/42.857/66.667 percent of the bid
to return to honest, and with an assumed 50
percent recovery amendment ends at 135/120/105/
90 percent of honest. Cutting quantity at a
fixed total raises the unit price by about
11.111/25/33.333/100 percent for assumed cuts of
10/20/25/50 percent. At least one undisclosed-
scope amendment among an assumed 1/3/5/10/20 has
chance about 5/14.263/22.622/40.126/64.151
percent at an assumed 5 percent per amendment,
about 10/27.1/40.951/65.132/87.842 percent at an
assumed 10 percent and about 20/48.8/67.232/
89.263/98.847 percent at an assumed 20 percent.

Teto sobre o original limita o total a 110/125/
150/200% com tetos assumidos de 10/25/50/100%.
Aditivos assumidos de 25% compõem para cerca de
25/56,25/95,312/144,141/281,47/831,323% do
original com 1/2/3/4/6/10 aditivos assumidos.
Superar teto assumido de 25/50/100% leva só 5/9/
15 aditivos assumidos de 5% do vigente, ou 3/5/8
de 10% assumidos. Proposta 10/20/30/40%
assumidos abaixo de preço honesto assumido de
100 precisa de aditivo de cerca de 11,111/25/
42,857/66,667% da proposta para voltar ao honesto
e, com aditivo de recuperação assumido de 50%,
termina em 135/120/105/90% do honesto. Cortar
quantidade mantendo o total eleva o preço
unitário em cerca de 11,111/25/33,333/100% com
cortes assumidos de 10/20/25/50%. Pelo menos um
aditivo com escopo não declarado entre 1/3/5/10/
20 assumidos tem chance de cerca de 5/14,263/
22,622/40,126/64,151% com 5% assumidos por
aditivo, cerca de 10/27,1/40,951/65,132/87,842%
com 10% assumidos e cerca de 20/48,8/67,232/
89,263/98,847% com 20% assumidos.

Reading: a per-amendment percentage on the
current price compounds past any cap it was meant
to respect, a lowball is a loan repaid by
amendment, and a total-preserving quantity cut is
a unit price increase. Consequences for the plan:
cumulative cap on the original, running sum
published at each amendment, bid comparison with
expected recovery, unit price before and after
quantity cuts, re-tender trigger before the cap
is crossed.

Leitura: percentual por aditivo sobre o vigente
compõe além de qualquer teto que deveria
respeitar, proposta baixa é empréstimo pago em
aditivo e corte de quantidade com total mantido
é aumento de preço unitário. Consequências para o
plano: teto cumulativo sobre o original, soma
corrida publicada a cada aditivo, comparação de
propostas com recuperação esperada, preço
unitário antes e depois de cortes de quantidade,
gatilho de relicitação antes de cruzar o teto.

## Performance bonds: the bond fraction is not coverage / Garantias de execução: a fração da garantia não é cobertura

Exact arithmetic on assumed premises, not a claim
about any real contract, supplier, surety or bond
rule.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, fornecedor, garantidor
ou regra de garantia real.

| Assumed completion loss / Perda de conclusão assumida | Coverage by assumed 5% bond / Cobertura da garantia assumida de 5% | 10% | 20% | 30% | 50% |
|---:|---:|---:|---:|---:|---:|
| 10% | about / cerca de 50% | about / cerca de 100% | about / cerca de 100% | about / cerca de 100% | about / cerca de 100% |
| 25% | about / cerca de 20% | about / cerca de 40% | about / cerca de 80% | about / cerca de 100% | about / cerca de 100% |
| 50% | about / cerca de 10% | about / cerca de 20% | about / cerca de 40% | about / cerca de 60% | about / cerca de 100% |
| 100% | about / cerca de 5% | about / cerca de 10% | about / cerca de 20% | about / cerca de 30% | about / cerca de 50% |

An assumed 10 percent bond leaves a shortfall of
0/15/40/90 percent of the contract at those
losses. At an assumed premium rate of 2 percent
of the bond, assumed bonds of 5/10/20/30/50
percent cost 0.1/0.2/0.4/0.6/1.0 percent of the
contract; break-even default probability equals
the premium rate when the loss reaches the bond
and rises to 4/6/10 percent for assumed bonds of
20/30/50 percent against an assumed 10 percent
loss. Expected payout at an assumed 50 percent
loss and assumed default probability 0.05 is
0.25/0.5/1.0/1.5/2.5 percent of the contract.
Assumed surety non-payment of 1/5/10/20 percent
leaves 99/95/90/80 percent of the nominal bond.
With assumed exponential defect latency of mean
2 years, bond terms of an assumed 0.5/1/2/5/10
years expire before discovery with chance about
77.88/60.653/36.788/8.209/0.674 percent. One
surety behind an assumed 10/25/50/100 contracts
(default assumed 0.05 each, capacity an assumed
10 percent in full) is exceeded with chance about
8.614/12.711/3.778/1.147 percent, about 0.099/
0.170/0.054/0.018 unpaid claims expected;
capacity of an assumed 20 percent cuts exceedance
to about 1.150/0.121/0.003/0.000 percent.

Garantia assumida de 10% deixa descoberto de
0/15/40/90% do contrato nessas perdas. A taxa de
prêmio assumida de 2% da garantia, garantias
assumidas de 5/10/20/30/50% custam 0,1/0,2/0,4/
0,6/1,0% do contrato; a probabilidade de
inadimplência de equilíbrio é a própria taxa de
prêmio quando a perda alcança a garantia e sobe
para 4/6/10% com garantias assumidas de 20/30/50%
contra perda assumida de 10%. O pagamento esperado
com perda assumida de 50% e probabilidade de
inadimplência assumida de 0,05 é 0,25/0,5/1,0/1,5/
2,5% do contrato. Não pagamento assumido do
garantidor de 1/5/10/20% deixa 99/95/90/80% da
garantia nominal. Com latência de defeito
exponencial assumida de média de 2 anos, prazos
de garantia assumidos de 0,5/1/2/5/10 anos vencem
antes da descoberta com chance de cerca de 77,88/
60,653/36,788/8,209/0,674%. Um só garantidor atrás
de 10/25/50/100 contratos assumidos (inadimplência
assumida de 0,05 cada, capacidade assumida de 10%
integral) é superado com chance de cerca de 8,614/
12,711/3,778/1,147%, cerca de 0,099/0,170/0,054/
0,018 sinistros não pagos esperados; capacidade
assumida de 20% corta a superação para cerca de
1,150/0,121/0,003/0,000%.

Reading: the bond fraction states neither coverage
nor cost-effectiveness; loss distribution, premium
rate, conditional non-payment, term against defect
latency and surety concentration decide what the
bond is worth. Consequences for the plan: coverage
and shortfall per loss level, premium and
break-even default probability, conditional
non-payment, term against latency, concentration
with capacity-exceedance chance, all declared.

Leitura: a fração da garantia não declara nem
cobertura nem custo-efetividade; distribuição de
perda, taxa de prêmio, não pagamento condicional,
prazo contra latência de defeito e concentração do
garantidor decidem quanto a garantia vale.
Consequências para o plano: cobertura e descoberto
por nível de perda, prêmio e probabilidade de
inadimplência de equilíbrio, não pagamento
condicional, prazo contra latência e concentração
com chance de superação de capacidade, tudo
declarado.

## Liquidated damages: the cap switches deterrence off / Multa por atraso: o teto desliga a dissuasão

Exact arithmetic on assumed premises, not a claim
about any real contract, penalty clause or delay.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, cláusula de multa ou
atraso real.

| Assumed daily rate / Taxa diária assumida | Days to assumed 10% cap / Dias até o teto assumido de 10% | Penalty at assumed 30-day delay / Multa com atraso assumido de 30 dias | Penalty at assumed 365-day delay / Multa com atraso assumido de 365 dias |
|---:|---:|---:|---:|
| 0.1% | about / cerca de 100 | about / cerca de 3% | about / cerca de 10% |
| 0.25% | about / cerca de 40 | about / cerca de 7.5% | about / cerca de 10% |
| 0.5% | about / cerca de 20 | about / cerca de 10% | about / cerca de 10% |
| 1% | about / cerca de 10 | about / cerca de 10% | about / cerca de 10% |

Expected penalty under assumed exponential delay
of mean 30 days is about 2.893/5.523/7.299/8.504
percent of the contract at assumed rates of
0.1/0.25/0.5/1 percent per day with an assumed
10 percent cap, the cap binding with chance about
3.567/26.360/51.342/71.653 percent. Coverage of
an assumed buyer loss of 0.5 percent per day by
the assumed 0.5 percent rate capped at an assumed
10 percent is 100 percent up to day 20, then about
66.667/22.222/5.479 percent at assumed delays of
30/90/365 days. Saving an assumed 0.25 percent
per day against that rate nets -5 percent of the
contract at 20 assumed days but +12.5 percent at
90 assumed days. Assumed collection probability
of 0.25/0.5/0.9/1.0 makes the effective rate
0.125/0.25/0.45/0.5 percent per day.

Multa esperada sob atraso exponencial assumido de
média de 30 dias é cerca de 2,893/5,523/7,299/
8,504% do contrato a taxas assumidas de 0,1/0,25/
0,5/1% ao dia com teto assumido de 10%, o teto
vinculando com chance de cerca de 3,567/26,360/
51,342/71,653%. A cobertura de perda assumida do
comprador de 0,5% ao dia pela taxa assumida de
0,5% com teto assumido de 10% é 100% até o dia
20, depois cerca de 66,667/22,222/5,479% com
atrasos assumidos de 30/90/365 dias. Economizar
0,25% assumidos ao dia contra essa taxa rende -5%
do contrato em 20 dias assumidos, mas +12,5% em
90 dias assumidos. Probabilidade de cobrança
assumida de 0,25/0,5/0,9/1,0 faz a taxa efetiva de
0,125/0,25/0,45/0,5% ao dia.

Reading: rate and cap together set days to the
cap, after which marginal deterrence is zero,
coverage of the buyer's loss decays with delay,
and any positive daily saving makes further delay
pay; raising the rate mostly raises how often the
cap binds. Consequences for the plan: rate, cap
and days to the cap declared together, expected
penalty and cap-binding chance under a stated
delay distribution, coverage at short and long
delays, the saving rate at which delay pays, collection
probability, and escalation, step-in or termination
triggers that replace deterrence once the cap binds.

Leitura: taxa e teto juntos fixam os dias até o
teto, depois do qual a dissuasão marginal é zero,
a cobertura da perda do comprador decai com o
atraso e qualquer economia diária positiva faz o
atraso adicional compensar; elevar a taxa eleva
sobretudo a frequência com que o teto vincula.
Consequências para o plano: taxa, teto e dias até
o teto declarados juntos, multa esperada e chance
de o teto vincular sob distribuição de atraso
declarada, cobertura em atrasos curtos e longos,
a taxa de economia em que atrasar compensa,
probabilidade de cobrança e gatilhos de
escalonamento, intervenção ou rescisão que
substituem a dissuasão quando o teto vincula.

## Advance payment: paid ahead of certified value / Pagamento adiantado: pago à frente do valor certificado

Exact arithmetic on assumed premises, not a claim
about any real contract, advance or default.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, adiantamento ou
inadimplência real.

| Assumed advance / Adiantamento assumido | Exposure at assumed 0% progress / Exposição com avanço assumido de 0% | Exposure at assumed 50% progress / Exposição com avanço assumido de 50% | Exposure at assumed 90% progress / Exposição com avanço assumido de 90% |
|---:|---:|---:|---:|
| 10% | about / cerca de 10% | about / cerca de 5% | about / cerca de 1% |
| 20% | about / cerca de 20% | about / cerca de 10% | about / cerca de 2% |
| 30% | about / cerca de 30% | about / cerca de 15% | about / cerca de 3% |

Exposure is a(1-x) under proportional recovery,
so the assumed 20 percent advance leaves
20/15/10/5/2 percent of the contract ahead of
certified value at assumed progress of
0/25/50/75/90 percent. Accelerated recovery by
assumed factor 1.5/2/3 clears it at about
66.667/50/33.333 percent progress. At assumed
recovery 0.25, default at assumed progress
0/25/50/75 percent loses 15/11.25/7.5/3.75
percent of the contract; at assumed default
probability 0.05 expected loss is 0.375 percent
with uniform default timing and 0.75 percent
concentrated at the start. Financing value of
the assumed 20 percent advance over an assumed
2 years at an assumed 10 percent rate is
2 percent of the contract. Net position with
assumed retention of 5/10 percent crosses zero
at 80/about 66.667 percent progress.

A exposição é a(1-x) sob recuperação
proporcional, então o adiantamento assumido de
20% deixa 20/15/10/5/2% do contrato à frente do
valor certificado com avanço assumido de
0/25/50/75/90%. Recuperação acelerada por fator
assumido de 1,5/2/3 o quita com cerca de
66,667/50/33,333% de avanço. Com recuperação
assumida de 0,25, inadimplir com avanço assumido
de 0/25/50/75% perde 15/11,25/7,5/3,75% do
contrato; com probabilidade de inadimplência
assumida de 0,05 a perda esperada é 0,375% com
momento uniforme e 0,75% concentrado no início.
O valor de financiamento do adiantamento
assumido de 20% por 2 anos assumidos a taxa
assumida de 10% é 2% do contrato. A posição
líquida com retenção assumida de 5/10% cruza
zero com 80/cerca de 66,667% de avanço.

Reading: proportional recovery keeps the buyer
ahead of value for the whole contract, default
timing doubles expected loss, and the financing
value sets the discount the advance must earn.
Consequences for the plan: exposure curve,
recovery factor and clearing progress, loss by
progress and recovery, financing value against
claimed discount, retention net-zero progress,
and guarantee covering positive exposure, all
declared.

Leitura: a recuperação proporcional mantém o
comprador à frente do valor durante todo o
contrato, o momento da inadimplência dobra a
perda esperada e o valor de financiamento fixa o
desconto que o adiantamento precisa render.
Consequências para o plano: curva de exposição,
fator de recuperação e avanço de quitação, perda
por avanço e recuperação, valor de financiamento
contra desconto alegado, avanço de posição
líquida zero da retenção e garantia cobrindo a
exposição positiva, tudo declarado.

## Price indexation: the index is not the cost / Reajuste de preço: o índice não é o custo

Exact arithmetic on assumed premises, not a claim
about any real contract, index or cost.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, índice ou custo real.

| Assumed cost growth / Crescimento assumido do custo | Assumed index growth / Crescimento assumido do índice | Years until assumed 10% margin reaches zero / Anos até a margem assumida de 10% chegar a zero |
|---:|---:|---:|
| 5% | 0% | about / cerca de 2.159 |
| 8% | 0% | about / cerca de 1.369 |
| 6% | 5% | about / cerca de 11.115 |
| 8% | 5% | about / cerca de 3.740 |
| 10% | 5% | about / cerca de 2.265 |
| 8% | 8% | never / nunca |

Margin at assumed cost share 90 percent, assumed
cost growth 8 percent and assumed index growth
5 percent falls from 10 percent to about
7.429/4.784/2.063 percent of the current price at
assumed years 1/2/3 and turns negative by assumed
year 4. Index lag of assumed 3/6/12 months at
assumed growth 8 percent shortfalls about
1.906/3.775/7.407 percent. An assumed cap of
5 percent against assumed index growth of
8 percent leaves price about 8.104/13.138/24.551
percent below the uncapped path at assumed years
3/5/10. Assumed component growth 10/0/15 percent
with assumed cost weights 0.5/0.3/0.2 grows cost
8 percent while assumed index weights 0.2/0.6/0.2
grow the index 5 percent. Assumed imported share
40 percent with assumed depreciation 20/30 percent
cuts the assumed 10 percent margin to 2.8/-0.8
percent; break-even depreciation is about
27.778 percent. Reversed, assumed index growth
8 percent against cost growth 5 percent inflates
margin to about 21.825 percent by assumed year 5.

A margem com participação assumida do custo de
90%, crescimento assumido do custo de 8% e
crescimento assumido do índice de 5% cai de 10%
para cerca de 7,429/4,784/2,063% do preço vigente
nos anos assumidos 1/2/3 e fica negativa no ano
assumido 4. Defasagem assumida do índice de
3/6/12 meses com crescimento assumido de 8% deixa
falta de cerca de 1,906/3,775/7,407%. Teto assumido
de 5% contra crescimento assumido do índice de 8%
deixa o preço cerca de 8,104/13,138/24,551% abaixo
da trajetória sem teto nos anos assumidos 3/5/10.
Crescimento assumido dos componentes de 10/0/15%
com pesos assumidos de custo 0,5/0,3/0,2 faz o
custo crescer 8%, enquanto pesos assumidos do
índice 0,2/0,6/0,2 fazem o índice crescer 5%.
Participação importada assumida de 40% com
desvalorização assumida de 20/30% corta a margem
assumida de 10% para 2,8/-0,8%; a desvalorização
de equilíbrio é cerca de 27,778%. Invertido,
crescimento assumido do índice de 8% contra
crescimento do custo de 5% infla a margem para
cerca de 21,825% no ano assumido 5.

Reading: a small annual gap between cost and index
compounds to zero margin inside a normal contract
duration, lag and caps are silent cuts, basket
weights create the gap, and the windfall direction
is symmetric. Consequences for the plan: cost
share and basket weights against index weights,
break-even years against duration, lag shortfall,
cap shortfall path, imported share with break-even
depreciation, and symmetric windfall, all declared.

Leitura: uma diferença anual pequena entre custo e
índice compõe até margem zero dentro de uma
duração normal de contrato, defasagem e tetos são
cortes silenciosos, os pesos da cesta criam a
diferença e a direção do ganho extraordinário é
simétrica. Consequências para o plano: participação
do custo e pesos da cesta contra pesos do índice,
anos até o equilíbrio contra a duração, falta da
defasagem, trajetória de falta do teto,
participação importada com desvalorização de
equilíbrio e ganho simétrico, tudo declarado.

## Performance payment: the cap is the incentive / Pagamento por desempenho: o teto é o incentivo

Exact arithmetic on assumed premises, not a claim
about any real contract, target or measurement.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, meta ou medição real.

| Assumed shortfall (points) / Falta assumida (pontos) | Deduction, % of payment / Dedução, % do pagamento | With assumed 0.5-point deadband / Com faixa morta assumida de 0,5 ponto |
|---:|---:|---:|
| 0 | 0 | 0 |
| 0.5 | 1 | 0 |
| 1 | 2 | 1 |
| 2 | 4 | 3 |
| 5 | 10 | 9 |
| 7.5 | 15 (cap / teto) | 14 |
| 10 | 15 (cap / teto) | 15 (cap / teto) |
| 20 | 15 (cap / teto) | 15 (cap / teto) |

Assumed rate 2 percent of payment per point,
assumed cap 15 percent: the cap binds from an
assumed shortfall of 7.5 points on, and beyond it
the marginal incentive to recover availability is
zero exactly where the service is worst. Saturation
shortfall cap/rate is an assumed 10/7.5/10/3 points
at assumed cap/rate pairs 10/1, 15/2, 20/2 and
15/5, so a steep rate with a low cap stops
incentivising sooner, not later. Measurement noise
taxes a compliant operator: at true shortfall zero,
expected deduction rate x sigma/sqrt(2pi) is about
0.080/0.199/0.399/0.798 percent of payment at
assumed sigma of 0.1/0.25/0.5/1.0 points, the
95th-percentile deduction is about 1.645 percent
at assumed sigma of 0.5, and averaging over an
assumed window of 12 independent months cuts the
expected false deduction to about 0.115 percent
from about 0.399 percent monthly, at the price of
slower response. Against an assumed margin of
10 percent of payment, deductions of 2/5/10/15
percent of payment are 20/50/100/150 percent of
the margin. With an assumed trigger probability of
0.2 per indicator, at least one of an assumed
5 indicators deducts in about 67.232 percent of
periods; separate assumed caps of 15 percent stack
to 75 percent, while a shared cap lets the first
indicator saturate the rest.

Taxa assumida de 2% do pagamento por ponto, teto
assumido de 15%: o teto vincula a partir de falta
assumida de 7,5 pontos e, além dele, o incentivo
marginal para recuperar disponibilidade é zero
exatamente onde o serviço está pior. A falta de
saturação teto/taxa é de 10/7,5/10/3 pontos
assumidos nos pares assumidos teto/taxa 10/1,
15/2, 20/2 e 15/5, logo taxa íngreme com teto
baixo para de incentivar mais cedo, não mais tarde.
Ruído de medição taxa quem cumpre: com falta
verdadeira zero, a dedução esperada
taxa × sigma/raiz(2pi) é cerca de
0,080/0,199/0,399/0,798% do pagamento com sigma
assumido de 0,1/0,25/0,5/1,0 ponto, o percentil 95
da dedução é cerca de 1,645% com sigma assumido de
0,5, e a média em janela assumida de 12 meses
independentes corta a dedução falsa esperada para
cerca de 0,115% contra cerca de 0,399% mensal, ao
preço de resposta mais lenta. Contra margem
assumida de 10% do pagamento, deduções de
2/5/10/15% do pagamento são 20/50/100/150% da
margem. Com probabilidade assumida de disparo de
0,2 por indicador, pelo menos um de 5 indicadores
assumidos deduz em cerca de 67,232% dos períodos;
tetos separados assumidos de 15% empilham para
75%, enquanto teto compartilhado deixa o primeiro
indicador saturar os demais.

Reading: the deduction rate only incentivises below
the saturation shortfall, measurement noise creates
a false-deduction tax that averaging trades against
response speed, the cap can exceed the whole
margin, and stacked indicators multiply exposure.
Consequences for the plan: target, rate, cap and
saturation shortfall against the plausible range,
deadband, measurement sigma with expected false
deduction, averaging window, deduction as a share
of margin, and stacked versus shared caps, all
declared.

Leitura: a taxa de dedução só incentiva abaixo da
falta de saturação, o ruído de medição cria um
imposto de dedução falsa que a média troca por
velocidade de resposta, o teto pode superar a
margem inteira e indicadores empilhados multiplicam
a exposição. Consequências para o plano: meta,
taxa, teto e falta de saturação contra a faixa
plausível, faixa morta, sigma de medição com
dedução falsa esperada, janela de média, dedução
como fração da margem e tetos empilhados contra
compartilhados, tudo declarado.

## Retention holdback: held cash is not coverage / Retenção contratual: caixa retido não é cobertura

Exact arithmetic on assumed premises, not a claim
about any real contract, defect or release rule.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, defeito ou regra de
liberação real.

| Assumed retention, % of contract / Retenção assumida, % do contrato | Financing, assumed 1 year / Financiamento, 1 ano assumido | Financing, assumed 2 years / Financiamento, 2 anos assumidos | Defect exceeds it, assumed mean 3% / Defeito supera, média assumida de 3% | Expected uncovered / Descoberto esperado |
|---:|---:|---:|---:|---:|
| 2.5 | 0.25% | 0.525% | 43.460% | 1.304% |
| 5 | 0.5% | 1.05% | 18.888% | 0.567% |
| 10 | 1.0% | 2.1% | 3.567% | 0.107% |

The cap is reached at progress cap/rate when the
assumed cap does not exceed the assumed rate, and
never when it does: an assumed rate of 5 with an
assumed cap of 5 reaches the cap only at
100 percent progress, an assumed rate of 10 with an
assumed cap of 5 at 50 percent, and an assumed rate
of 2.5 with an assumed cap of 5 never holds more
than 2.5 percent. Financing at an assumed cost of
capital of 10 percent a year is in the table; with
assumed uniform payments over an assumed 2-year
build at the assumed reference rate and cap, the
balance integral is about 10/15 percent-years for
full release after an assumed defect period of
1/2 years and about 7.5/10 with half released at
completion. Timing thins coverage further: with
assumed exponential discovery latency of mean
2 years, about 60.653/36.788/8.209 percent of
defects are discovered only after an assumed
release at 1/2/5 years, so expected covered defect
cost at the assumed reference values is only about
0.957/1.538/2.234 percent against an assumed mean
defect cost of 3 percent. Against an assumed
margin of 10 percent, an assumed retention of
2.5/5/10 percent holds 25/50/100 percent of the
whole margin, and an assumed extra 1/3/6/12 months
of release delay on an assumed retained 5 percent
costs about 0.040/0.121/0.244/0.5 percent of the
contract.

O teto é alcançado no avanço teto/taxa quando o
teto assumido não supera a taxa assumida, e nunca
quando supera: taxa assumida de 5 com teto
assumido de 5 só alcança o teto com 100% de
avanço, taxa assumida de 10 com teto assumido de
5 aos 50%, e taxa assumida de 2,5 com teto
assumido de 5 nunca retém mais de 2,5%. O
financiamento a custo de capital assumido de 10%
ao ano está na tabela; com pagamentos uniformes
assumidos em obra assumida de 2 anos à taxa e ao
teto de referência assumidos, a integral do saldo
é cerca de 10/15 por cento-anos com liberação
total após período de defeitos assumido de 1/2
anos e cerca de 7,5/10 com metade liberada na
conclusão. O tempo afina a cobertura ainda mais:
com latência de descoberta exponencial assumida
de média de 2 anos, cerca de 60,653/36,788/8,209%
dos defeitos só são descobertos após liberação
assumida em 1/2/5 anos, logo o custo de defeito
coberto esperado nos valores de referência
assumidos é só cerca de 0,957/1,538/2,234% contra
custo médio de defeito assumido de 3%. Contra
margem assumida de 10%, retenção assumida de
2,5/5/10% retém 25/50/100% da margem inteira, e
1/3/6/12 meses extras assumidos de atraso de
liberação sobre 5% retidos assumidos custam cerca
de 0,040/0,121/0,244/0,5% do contrato.

Reading: the headline cap may never be held, the
held balance is financed back into the bid, defect
cost can exceed the retention, and a short defect
period releases the money before the defects it
was held for are discovered. Consequences for the
plan: rate, cap and progress at which the cap is
reached, balance integral and financing cost,
half against full release, defect mean with
exceedance and expected uncovered cost, discovery
latency against release date with effective
covered cost, retention as a share of margin, and
a release deadline with delay cost, all declared.

Leitura: o teto anunciado pode nunca ser retido, o
saldo retido é financiado de volta na proposta, o
custo de defeito pode superar a retenção e
período de defeitos curto libera o dinheiro antes
de os defeitos para os quais ele foi retido serem
descobertos. Consequências para o plano: taxa,
teto e avanço em que o teto é alcançado, integral
do saldo e custo de financiamento, metade contra
liberação total, média de defeito com superação e
custo descoberto esperado, latência de descoberta
contra data de liberação com custo coberto
efetivo, retenção como fração da margem e prazo
de liberação com custo do atraso, tudo declarado.

## Termination transition: an exit clause is not continuity / Transição na rescisão: cláusula de saída não é continuidade

Exact arithmetic on assumed premises, not a claim
about any real contract, notice rule or supplier.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, regra de aviso ou
fornecedor real.

| Assumed notice, months / Aviso assumido, meses | Replacement ready, assumed lead mean 12 months / Substituto pronto, média assumida de 12 meses | Expected gap, months / Hiato esperado, meses | Key staff left, assumed attrition 5%/month / Pessoal-chave restante, atrito assumido de 5%/mês |
|---:|---:|---:|---:|
| 3 | 22.120% | 9.346 | 85.737% |
| 6 | 39.347% | 7.278 | 73.509% |
| 12 | 63.212% | 4.415 | 54.036% |
| 24 | 86.466% | 1.624 | — |

With an assumed lead mean of 18 months even an
assumed 24-month notice leaves about 4.745
expected gap months. Assumed key-staff attrition
of 10 percent a month leaves about 28.243 percent
after an assumed 12 months. Straight-line over an
assumed 10-year term, exit at an assumed 1/2/5
years leaves about 90/80/50 percent of the assumed
capital unamortized (75 percent at 5 years on an
assumed 20-year term). An assumed 200 handover
items each missing with assumed probability
1 percent are all present only about 13.398
percent of the time, with 2 expected missing; an
assumed 1000 items at an assumed 0.1 percent are
complete only about 36.770 percent of the time.
An assumed 1/3/6/12 months of full dual running
costs about 8.333/25/50/100 percent of a year of
service.

Com média assumida de prazo de 18 meses, mesmo
aviso assumido de 24 meses deixa cerca de 4,745
meses esperados de hiato. Atrito assumido de
pessoal-chave de 10% ao mês deixa cerca de
28,243% após 12 meses assumidos. Linear sobre
prazo assumido de 10 anos, sair em 1/2/5 anos
assumidos deixa cerca de 90/80/50% do capital
assumido não amortizado (75% aos 5 anos num prazo
assumido de 20 anos). Duzentos itens assumidos de
entrega, cada um faltando com probabilidade
assumida de 1%, estão todos presentes só cerca de
13,398% das vezes, com 2 faltantes esperados;
1.000 itens assumidos a 0,1% assumido só estão
completos cerca de 36,770% das vezes. Operação
dupla integral assumida de 1/3/6/12 meses custa
cerca de 8,333/25/50/100% de um ano de serviço.

Reading: longer notice shrinks the expected gap
without zeroing it, the people meant to assist
the exit leave during the window, compensation
disputes the unamortized balance, and handover
completeness multiplies down with inventory size.
Consequences for the plan: notice against lead-time
distribution with readiness and expected gap,
attrition against the assistance window,
unamortized capital by exit year, handover
completeness with expected missing items, and
overlap budgeted as a share of the service year,
all declared.

Leitura: aviso mais longo encolhe o hiato esperado
sem zerá-lo, as pessoas que deveriam assistir à
saída saem durante a janela, a compensação disputa
o saldo não amortizado e a completude da entrega
multiplica para baixo com o tamanho do inventário.
Consequências para o plano: aviso contra
distribuição do prazo com prontidão e hiato
esperado, atrito contra a janela de assistência,
capital não amortizado por ano de saída,
completude da entrega com faltantes esperados e
sobreposição orçada como fração do ano de serviço,
tudo declarado.

## Escrow deposit: a sealed box is not a rebuild / Depósito em custódia: caixa lacrada não é reconstrução

Exact arithmetic on assumed premises, not a claim
about any real escrow, supplier or deposit rule.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre custódia, fornecedor ou regra
de depósito real.

| Assumed deposit interval, months / Intervalo assumido de depósito, meses | Expected undeposited releases, assumed 2/month / Lançamentos sem depósito esperados, 2 assumidos/mês | Worst case / Pior caso | Annual cost, assumed 0.1% per deposit / Custo anual, 0,1% assumido por depósito |
|---:|---:|---:|---:|
| 1 | 1 | 2 | 1.2% |
| 3 | 3 | 6 | 0.4% |
| 6 | 6 | 12 | 0.2% |
| 12 | 12 | 24 | 0.1% |

An assumed 50 deposit items each present with
assumed probability 99 percent are all present
only about 60.501 percent of the time, and an
assumed 100 items about 36.603 percent, with
0.5/1.0 expected missing. An assumed defective
rate of 30 percent leaves about 70 percent
usable with no verification and about
85/97/99.7 percent when verification detects an
assumed 50/90/99 percent of defects; keeping an
assumed 1/2/3/5 versions gives at least one good
deposit about 70/91/97.3/99.757 percent of the
time. Multiplying assumed scope share by the
assumed reference completeness and verified
usability, an assumed 100/80 percent scope reads
about 58.686/46.948 percent effective. An assumed
exponential release latency of mean 3 months
lands within an assumed 1/3/6-month deadline
only about 28.347/63.212/86.466 percent of the
time.

Cinquenta itens assumidos de depósito, cada um
presente com probabilidade assumida de 99%,
estão todos presentes só cerca de 60,501% das
vezes, e 100 itens assumidos cerca de 36,603%,
com 0,5/1,0 faltantes esperados. Taxa assumida
de defeito de 30% deixa cerca de 70% utilizável
sem verificação e cerca de 85/97/99,7% quando a
verificação detecta 50/90/99% assumidos dos
defeitos; guardar 1/2/3/5 versões assumidas dá
pelo menos um depósito bom cerca de
70/91/97,3/99,757% das vezes. Multiplicando
fração de escopo assumida pela completude de
referência assumida e pela utilizabilidade
verificada, escopo assumido de 100/80% lê cerca
de 58,686/46,948% efetivo. Latência exponencial
assumida de liberação com média de 3 meses chega
dentro de prazo assumido de 1/3/6 meses só cerca
de 28,347/63,212/86,466% das vezes.

Reading: staleness grows with interval times
release rate, completeness multiplies down with
inventory size, an unverified deposit is usable
only if it was never defective, and scope caps
effective coverage below the headline.
Consequences for the plan: interval against
release rate, item inventory with completeness,
verification by actual rebuild or versions kept,
scope including keys, environment, data and
rights with effective coverage, release latency
against deadline, and annual cost, all declared.

Leitura: a defasagem cresce com intervalo vezes
taxa de lançamentos, a completude multiplica
para baixo com o tamanho do inventário, depósito
não verificado só serve se nunca foi defeituoso
e o escopo limita a cobertura efetiva abaixo do
anunciado. Consequências para o plano: intervalo
contra taxa de lançamentos, inventário de itens
com completude, verificação por reconstrução
real ou versões guardadas, escopo incluindo
chaves, ambiente, dados e direitos com cobertura
efetiva, latência de liberação contra prazo e
custo anual, tudo declarado.

## Step-in rights: a right to take over is not a team / Direito de intervenção: direito de assumir não é equipe

Exact arithmetic on assumed premises, not a claim
about any real contract, operator or step-in rule.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, operador ou regra de
intervenção real.

| Assumed cure period, days / Prazo assumido de cura, dias | Exposure with assumed 7-day detection / Exposição com detecção assumida de 7 dias | Cure within period, assumed mean 30 days / Cura dentro do prazo, média assumida de 30 dias | Expected excess, days / Excesso esperado, dias |
|---:|---:|---:|---:|
| 0 | 7 | 0% | 30 |
| 15 | 22 | 39.347% | 18.196 |
| 30 | 37 | 63.212% | 11.036 |
| 60 | 67 | 86.466% | 4.06 |

An assumed 10 readiness items each ready with
assumed probability 95 percent are all ready only
about 59.874 percent of the time, and an assumed
20 items about 35.849 percent, with 0.5/1.0
expected missing. An assumed exponential
mobilization of mean 7 days lands within an
assumed 2/7/14/30-day deadline only about
24.852/63.212/86.466/98.624 percent of the time.
Multiplying assumed scope share by the assumed
reference readiness and mobilization, an assumed
100/80 percent scope reads about 37.847/30.278
percent effective. With an assumed readiness
half-life of 6 months, exercising every assumed
3/6/12/24 months keeps average readiness about
84.511/72.135/54.101/33.813 percent. An assumed
standby cost of 1 percent a year breaks even
against an assumed avoided loss of 10/25/50
percent only at about 10/4/2 percent annual event
probability. An assumed exponential recovery of
mean 60 days lands within an assumed 30/90/180/
365-day cap only about 39.347/77.687/95.021/
99.772 percent of the time.

Dez itens assumidos de prontidão, cada um pronto
com probabilidade assumida de 95%, estão todos
prontos só cerca de 59,874% das vezes, e 20 itens
assumidos cerca de 35,849%, com 0,5/1,0 faltantes
esperados. Mobilização exponencial assumida de
média de 7 dias chega dentro de prazo assumido de
2/7/14/30 dias só cerca de
24,852/63,212/86,466/98,624% das vezes.
Multiplicando fração de escopo assumida pela
prontidão e mobilização de referência assumidas,
escopo assumido de 100/80% lê cerca de
37,847/30,278% efetivo. Com meia-vida assumida de
prontidão de 6 meses, exercitar a cada 3/6/12/24
meses assumidos mantém prontidão média de cerca
de 84,511/72,135/54,101/33,813%. Custo assumido de
prontidão permanente de 1% ao ano só empata contra
perda evitada assumida de 10/25/50% com
probabilidade anual do evento de cerca de
10/4/2%. Recuperação exponencial assumida de
média de 60 dias chega dentro de teto assumido de
30/90/180/365 dias só cerca de
39,347/77,687/95,021/99,772% das vezes.

Reading: exposure is detection plus cure before
the right is exercisable, readiness multiplies
down with inventory size, mobilization and
recovery are distributions against deadlines, and
scope caps effective coverage below the headline.
Consequences for the plan: trigger measurement and
exposure days, cure probability and excess,
readiness inventory, mobilization against
deadline, scope with effective coverage, exercise
interval against decay, standby cost against
breakeven, and duration cap against recovery, all
declared.

Leitura: a exposição é detecção mais cura antes de
o direito ser exercível, a prontidão multiplica
para baixo com o tamanho do inventário,
mobilização e recuperação são distribuições contra
prazos e o escopo limita a cobertura efetiva
abaixo do anunciado. Consequências para o plano:
medição do gatilho e dias de exposição,
probabilidade e excesso da cura, inventário de
prontidão, mobilização contra prazo, escopo com
cobertura efetiva, intervalo de exercício contra
decaimento, custo de prontidão contra equilíbrio
e teto de duração contra recuperação, tudo
declarado.

## Liability cap: a liability cap is not a loss cap / Teto de responsabilidade: teto de responsabilidade não é teto de perda

Exact arithmetic on assumed premises, not a claim
about any real contract, operator or liability rule.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, operador ou regra de
responsabilidade real.

| Assumed loss, % of contract / Perda assumida, % do contrato | Coverage by assumed 10% cap / Cobertura do teto assumido de 10% | Uncovered, % of contract / Descoberto, % do contrato | Recovery with assumed insurance tower / Recuperação com torre de seguro assumida |
|---:|---:|---:|---:|
| 10 | 100% | 0% | 10% |
| 25 | 40% | 15% | 20% |
| 50 | 20% | 40% | 35% |
| 100 | 10% | 90% | 35% |

An assumed per-claim cap of 10 percent exposes
10/30/50/100 percent across an assumed 1/3/5/10
claims, against 10 percent under an aggregate cap.
With an assumed loss of 100 percent and an assumed
cap of 10 percent, an assumed carve-out share of
0/10/25/50 percent recovers 10/20/35/60 percent.
The tower above assumes insurance of limit
25 percent above an assumed deductible of
15 percent, so the band between cap and deductible
is nobody's layer. An assumed exponential loss of
mean 25 percent exceeds an assumed cap of
5/10/25/50 percent about 81.873/67.032/36.788/
13.534 percent of the time, with expected recovery
about 4.532/8.242/15.803/21.617 percent. An assumed
cap of 10/25/50/100 percent is 0.5/1.25/2.5/5 years
of assumed annual fees of 20 percent. An assumed
exponential claim latency of mean 2 years lands
within an assumed survival of 0.5/1/2/5/10 years
only about 22.120/39.347/63.212/91.792/99.326
percent of the time, and nominal 20 percent
coverage reads about 12.010 percent effective after
assumed survival capture and collectability.

Teto assumido por sinistro de 10% expõe
10/30/50/100% em 1/3/5/10 sinistros assumidos,
contra 10% sob teto agregado. Com perda assumida
de 100% e teto assumido de 10%, fração assumida de
exclusão de 0/10/25/50% recupera 10/20/35/60%. A
torre acima assume seguro de limite de 25% acima
de franquia assumida de 15%, logo a faixa entre
teto e franquia é camada de ninguém. Perda
exponencial assumida de média de 25% supera teto
assumido de 5/10/25/50% cerca de 81,873/67,032/
36,788/13,534% das vezes, com recuperação esperada
de cerca de 4,532/8,242/15,803/21,617%. Teto
assumido de 10/25/50/100% é 0,5/1,25/2,5/5 anos de
remuneração anual assumida de 20%. Latência
exponencial assumida de sinistro com média de
2 anos chega dentro de sobrevivência assumida de
0,5/1/2/5/10 anos só cerca de 22,120/39,347/63,212/
91,792/99,326% das vezes, e cobertura nominal de
20% lê cerca de 12,010% efetivo após captura
assumida de sobrevivência e cobrabilidade.

Reading: the cap limits payment, not loss; claim
count, carve-outs and the insurance gap decide what
the headline percentage means, and survival and
collectability multiply coverage down.
Consequences for the plan: cap against loss sizes
with uncovered bearer, per-claim against aggregate,
carve-out share, insurance gap band, cap-binding
probability, cap in years of fees and margin,
survival against latency, and effective coverage,
all declared.

Leitura: o teto limita o pagamento, não a perda;
contagem de sinistros, exclusões e o vão do seguro
decidem o que o percentual anunciado significa, e
sobrevivência e cobrabilidade multiplicam a
cobertura para baixo. Consequências para o plano:
teto contra tamanhos de perda com portador do
descoberto, por sinistro contra agregado, fração
de exclusão, faixa de vão do seguro, probabilidade
de o teto vincular, teto em anos de remuneração e
de margem, sobrevivência contra latência e
cobertura efetiva, tudo declarado.

## Force majeure: an excused outage is still an outage / Força maior: interrupção escusada continua sendo interrupção

Exact arithmetic on assumed premises, not a claim
about any real contract, event or relief rule.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contrato, evento ou regra de
escusa real.

| Assumed excused share / Fração escusada assumida | Counted downtime, assumed 30-day event / Indisponibilidade contada, evento assumido de 30 dias | Measured availability / Disponibilidade medida | Experienced downtime / Indisponibilidade vivida |
|---:|---:|---:|---:|
| 0% | 30 days / dias | 91.781% | 30 days / dias |
| 50% | 15 days / dias | 95.890% | 30 days / dias |
| 100% | 0 days / dias | 100% | 30 days / dias |

An assumed exponential notice delay of mean 7 days
lands within an assumed 2/5/10/30-day deadline only
about 24.852/51.046/76.035/98.624 percent of the
time; if late notice forfeits relief entirely, an
assumed 30-day event yields only about 7.456/15.314/
22.810/29.587 expected excused days. Residual loss
is (1 - mitigation) times loss: an assumed loss of
50 percent reads 50/37.5/25/12.5 percent at assumed
mitigation of 0/25/50/75 percent. An assumed
exponential duration of mean 30 days exceeds an
assumed 30/60/90/180-day threshold about 36.788/
13.534/4.979/0.248 percent of the time, with
expected excess of about 11.036/4.060/1.494/0.074
days. At assumed annual fees of 20 percent, paying
in full through an assumed 30/90/180-day event pays
about 1.644/4.932/9.863 percent of the contract for
no service. An assumed 90-day event at assumed
retained capacity of 0/25/50/75 percent is 90/67.5/
45/22.5 equivalent full-outage days. Assumed
repeated events of 20 days each reach 60/120
cumulative days at an assumed 3/6 events while no
single event crosses an assumed 30-day continuous
threshold, and nominal 100 percent relief reads
about 40.837 percent effective after assumed notice
capture and scope.

Atraso exponencial assumido de notificação com
média de 7 dias chega dentro de prazo assumido de
2/5/10/30 dias só cerca de 24,852/51,046/76,035/
98,624% das vezes; se notificação tardia faz
caducar toda a escusa, evento assumido de 30 dias
rende só cerca de 7,456/15,314/22,810/29,587 dias
escusados esperados. Perda residual é
(1 - mitigação) vezes a perda: perda assumida de
50% lê 50/37,5/25/12,5% com mitigação assumida de
0/25/50/75%. Duração exponencial assumida de média
de 30 dias supera limiar assumido de 30/60/90/180
dias cerca de 36,788/13,534/4,979/0,248% das vezes,
com excesso esperado de cerca de 11,036/4,060/
1,494/0,074 dias. Com remuneração anual assumida de
20%, pagar integralmente durante evento assumido de
30/90/180 dias paga cerca de 1,644/4,932/9,863% do
contrato por nenhum serviço. Evento assumido de
90 dias com capacidade retida assumida de
0/25/50/75% é 90/67,5/45/22,5 dias equivalentes de
interrupção total. Eventos repetidos assumidos de
20 dias cada chegam a 60/120 dias acumulados com
3/6 eventos assumidos sem nenhum evento isolado
cruzar limiar contínuo assumido de 30 dias, e
escusa nominal de 100% lê cerca de 40,837% efetivo
após captura assumida de notificação e escopo.

Reading: relief changes the score, not the outage;
notice deadlines, mitigation, payment during the
event and cumulative against continuous thresholds
decide what the clause means.
Consequences for the plan: excused share with counted
and experienced downtime, notice deadline against
delay distribution, mitigation with residual loss,
threshold as tail probability, paid-for absence,
equivalent full-outage days, recurrence, and
effective relief, all declared.

Leitura: a escusa muda a nota, não a interrupção;
prazo de notificação, mitigação, pagamento durante
o evento e limiar acumulado contra contínuo decidem
o que a cláusula significa. Consequências para o
plano: fração escusada com indisponibilidade contada
e vivida, prazo de notificação contra distribuição
do atraso, mitigação com perda residual, limiar como
probabilidade de cauda, ausência paga, dias
equivalentes de interrupção total, recorrência e
escusa efetiva, tudo declarado.

## Insurance coverage: nominal cover is not recovery / Seguro: cobertura nominal não é recuperação

Exact arithmetic on assumed premises, not a claim
about any real policy, premium or insurer.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre apólice, prêmio ou seguradora
real.

| Assumed loss / Perda assumida | Recovery, assumed deductible 5% and limit 50% / Recuperação, franquia assumida de 5% e limite de 50% | Share of loss / Fração da perda |
|---:|---:|---:|
| 5% | 0% | 0% |
| 10% | 5% | 50% |
| 25% | 20% | 80% |
| 50% | 45% | 90% |
| 100% | 50% | 50% |

An assumed insurer coinsurance share of 80/90/100
percent turns an assumed 45 percent recovery into
36/40.5/45 percent. An assumed exclusion share of
0/10/25/50 percent of an assumed 50 percent loss
recovers 45/40/32.5/20 percent, and an assumed
sublimit of 5/10/25/50 percent caps that recovery
at 5/10/25/45 percent. Assumed claims of 20 percent
against an assumed aggregate limit of 50 percent
pay 20/20/10/0/0 percent across the first five
assumed claims. An assumed exponential claim
latency of mean 2 years lands within an assumed
policy period of 0.5/1/2/5/10 years only about
22.120/39.347/63.212/91.792/99.326 percent of the
time. Expected recovery given a claim is about
17.698 percent (assumed exponential loss of mean
25 percent, deductible 5, limit 50), so an assumed
premium of 2 percent breaks even only near an
assumed claim probability of about 11.301 percent.
An assumed 30-day outage with an assumed waiting
period of 0/7/14/30 days leaves 30/23/16/0 covered
days, and nominal 90 percent cover reads about
26.913 percent effective after assumed claims-made
capture, collectability and scope.

Fração assumida de cosseguro da seguradora de
80/90/100% transforma recuperação assumida de 45%
em 36/40,5/45%. Fração assumida de exclusão de
0/10/25/50% de perda assumida de 50% recupera
45/40/32,5/20%, e sublimite assumido de 5/10/25/50%
limita essa recuperação a 5/10/25/45%. Sinistros
assumidos de 20% contra limite agregado assumido de
50% pagam 20/20/10/0/0% nos cinco primeiros
sinistros assumidos. Latência exponencial assumida
de sinistro com média de 2 anos chega dentro de
período assumido de apólice de 0,5/1/2/5/10 anos só
cerca de 22,120/39,347/63,212/91,792/99,326% das
vezes. A recuperação esperada dado um sinistro é
cerca de 17,698% (perda exponencial assumida de
média de 25%, franquia de 5, limite de 50), logo
prêmio assumido de 2% só empata perto de
probabilidade assumida de sinistro de cerca de
11,301%. Interrupção assumida de 30 dias com espera
assumida de 0/7/14/30 dias deixa 30/23/16/0 dias
cobertos, e cobertura nominal de 90% lê cerca de
26,913% efetivo após captura claims-made,
cobrabilidade e escopo assumidos.

Reading: the deductible erases small losses, the
limit truncates large ones, and exclusions,
sublimits, aggregate erosion, latency and
non-payment decide what the headline limit means.
Consequences for the plan: recovery against loss
sizes, coinsurance, exclusion share, sublimits,
aggregate erosion and reinstatement, claims-made
capture, premium against expected recovery,
collectability, waiting period, and effective
cover, all declared.

Leitura: a franquia apaga perdas pequenas, o limite
trunca as grandes, e exclusões, sublimites, erosão
do agregado, latência e não pagamento decidem o
que o limite anunciado significa. Consequências
para o plano: recuperação contra tamanhos de perda,
cosseguro, fração de exclusão, sublimites, erosão
do agregado e reintegração, captura claims-made,
prêmio contra recuperação esperada, cobrabilidade,
período de espera e cobertura efetiva, tudo
declarado.

## Dispute resolution: a right to dispute is not a remedy in time / Resolução de disputas: direito de disputar não é remédio a tempo

Exact arithmetic on assumed premises, not a claim
about any real court, arbitration, contract or
claim.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre juízo, arbitragem, contrato ou
pretensão real.

| Assumed delay / Atraso assumido | Present value of assumed 25% claim at assumed 10%/yr discount / Valor presente de pretensão assumida de 25% a desconto assumido de 10%/ano | Share of claim / Fração da pretensão |
|---:|---:|---:|
| 0.5 yr / ano | about / cerca de 23.837% | about / cerca de 95.346% |
| 1 yr / ano | about / cerca de 22.727% | about / cerca de 90.909% |
| 2 yr / anos | about / cerca de 20.661% | about / cerca de 82.645% |
| 5 yr / anos | about / cerca de 15.523% | about / cerca de 62.092% |
| 10 yr / anos | about / cerca de 9.639% | about / cerca de 38.554% |

Assumed interest of 5 percent a year only partly
offsets assumed discounting at 10 percent: the
recovered share after an assumed 1/2/5/10 years is
about 95.455/91.116/79.247/62.801 percent. An
assumed exponential resolution time of mean 3
years lands within an assumed remaining term of
0.5/1/2/5/10 years only about 15.352/28.347/
48.658/81.112/96.433 percent of the time. An
assumed fixed dispute cost of 2 percent plus an
assumed variable cost of 10 percent of the claim
nets 2.5/7/20.5/43 percent on an assumed claim of
5/10/25/50 percent and breaks even only above an
assumed claim of about 2.222 percent. Assumed
sequential tiers of 30/60/90 days cumulate to
30/90/180 days; an assumed settle probability of
0.5 per tier still sends 12.5 percent of disputes
past all three, with expected time to settle or
exhaust of 82.5 days. An assumed exponential
interim-decision time of mean 30 days lands within
an assumed 7/14/30/90 days only about 20.811/
37.291/63.212/95.021 percent of the time, and an
assumed exponential discovery latency of mean 2
years lands within an assumed limitation period of
1/3/5/10 years about 39.347/77.687/91.792/99.326
percent of the time. An assumed settlement share
of 50/70/90 percent of an assumed 25 percent claim
pays 12.5/17.5/22.5 percent now, while litigating
at an assumed win probability of 0.6 after an
assumed 5-year delay expects only about 4.814
percent after assumed discounting and cost.
Withholding at assumed annual fees of 20 percent
through an assumed 0.5/1/2/5-year dispute withholds
10/20/40/100 percent of the contract, and a nominal
100 percent remedy reads about 28.314 percent
effective after assumed win probability,
discounting, collectability and scope.

Juros assumidos de 5% ao ano só compensam em parte
o desconto assumido de 10%: a fração recuperada
após 1/2/5/10 anos assumidos é cerca de 95,455/
91,116/79,247/62,801%. Tempo exponencial assumido
de resolução com média de 3 anos chega dentro de
prazo restante assumido de 0,5/1/2/5/10 anos só
cerca de 15,352/28,347/48,658/81,112/96,433% das
vezes. Custo fixo assumido de disputa de 2% mais
custo variável assumido de 10% da pretensão líquida
2,5/7/20,5/43% sobre pretensão assumida de
5/10/25/50% e só empata acima de pretensão assumida
de cerca de 2,222%. Degraus sequenciais assumidos
de 30/60/90 dias acumulam 30/90/180 dias;
probabilidade assumida de acordo de 0,5 por degrau
ainda manda 12,5% das disputas para além dos três,
com tempo esperado até acordo ou esgotamento de
82,5 dias. Tempo exponencial assumido de decisão
provisória com média de 30 dias chega dentro de
7/14/30/90 dias assumidos só cerca de 20,811/
37,291/63,212/95,021% das vezes, e latência
exponencial assumida de descoberta com média de
2 anos chega dentro de prazo prescricional assumido
de 1/3/5/10 anos cerca de 39,347/77,687/91,792/
99,326% das vezes. Fração assumida de acordo de
50/70/90% de pretensão assumida de 25% paga
12,5/17,5/22,5% agora, enquanto litigar com
probabilidade assumida de vitória de 0,6 após
atraso assumido de 5 anos espera só cerca de
4,814% após desconto e custo assumidos. Reter com
remuneração anual assumida de 20% durante disputa
assumida de 0,5/1/2/5 anos retém 10/20/40/100% do
contrato, e remédio nominal de 100% lê cerca de
28,314% efetivo após probabilidade de vitória,
desconto, cobrabilidade e escopo assumidos.

Reading: delay, cost and latency decide what a
dispute right is worth; a remedy after the term,
below break-even claim size, or after the outage
is a different remedy. Consequences for the plan:
delay against present value, interest offset,
resolution within term, dispute cost and break-even
claim, tier cumulation, interim capture, limitation
against discovery, settlement against expected
litigation, withholding and continuity, and
effective remedy, all declared.

Leitura: atraso, custo e latência decidem quanto
vale um direito de disputar; remédio depois do
prazo, abaixo do tamanho de equilíbrio ou depois
da interrupção é outro remédio. Consequências para
o plano: atraso contra valor presente, compensação
por juros, resolução dentro do prazo, custo da
disputa e pretensão de equilíbrio, acumulação de
degraus, captura provisória, prescrição contra
descoberta, acordo contra litígio esperado,
retenção e continuidade e remédio efetivo, tudo
declarado.

## Subcontracting: the contract you signed is not the chain that delivers / Subcontratação: o contrato que você assinou não é a cadeia que entrega

Exact arithmetic on assumed premises, not a claim
about any real contractor or subcontractor.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre contratada ou subcontratada real.

| Assumed tiers / Degraus assumidos | Value reaching bottom at assumed 10%/tier margin / Valor que chega à base com margem assumida de 10%/degrau | At assumed 20%/tier / Com 20% assumidos/degrau | Flow-down reach at assumed 0.90/tier / Alcance do repasse com 0,90 assumido/degrau |
|---:|---:|---:|---:|
| 1 | 90% | 80% | 90% |
| 2 | 81% | 64% | 81% |
| 3 | 72.9% | 51.2% | 72.9% |
| 4 | 65.61% | 40.96% | 65.61% |
| 5 | 59.049% | 32.768% | -- |

At assumed failure probability 0.05 each, at least
one of an assumed 1/2/3/5/10/20 subcontractors
fails about 5/9.75/14.263/22.622/40.126/64.151
percent of the time. An assumed payment lag of 30
days a tier over an assumed 1/2/3/4 tiers pays the
bottom after 30/60/90/120 days, a financing cost
at an assumed 2 percent a month of about 2/4.040/
6.121/8.243 percent of the subcontract value. An
assumed share of 10/25/50/80/100 percent with one
subcontractor expects only 0.5/1.25/2.5/4/5
percent loss at assumed failure probability 0.05
but risks the whole share; an assumed cap of 10/
20/25/50 percent forces at least 10/5/4/2
subcontractors. An assumed exponential substitute
mobilisation of mean 60 days lands within an
assumed 7/14/30/60/90/180 days only about 11.012/
20.811/39.347/63.212/77.687/95.021 percent of the
time. At assumed undisclosed probability 0.10 a
tier, at least one undisclosed link exists in an
assumed 1/2/3/4 tiers about 10/19/27.1/34.39
percent of the time. Against an assumed loss of 50
percent, an assumed subcontractor cap of 0/5/10/25
percent leaves a gap of 50/45/40/25 percent with
the prime, and nominal 100 percent control reads
58.32 percent effective after assumed flow-down,
visibility and step-in reach.

Com probabilidade assumida de falha de 0,05 cada,
pelo menos um de 1/2/3/5/10/20 subcontratados
assumidos falha cerca de 5/9,75/14,263/22,622/
40,126/64,151% das vezes. Defasagem assumida de
pagamento de 30 dias por degrau em 1/2/3/4 degraus
assumidos paga a base após 30/60/90/120 dias,
custo de financiamento a 2% assumidos ao mês de
cerca de 2/4,040/6,121/8,243% do valor
subcontratado. Fração assumida de 10/25/50/80/100%
com um subcontratado espera só 0,5/1,25/2,5/4/5%
de perda a probabilidade assumida de falha de 0,05
mas arrisca a fração inteira; teto assumido de 10/
20/25/50% força pelo menos 10/5/4/2
subcontratados. Mobilização exponencial assumida
de substituto com média de 60 dias chega dentro de
7/14/30/60/90/180 dias assumidos só cerca de
11,012/20,811/39,347/63,212/77,687/95,021% das
vezes. Com probabilidade assumida de não declaração
de 0,10 por degrau, pelo menos um elo não
declarado existe em 1/2/3/4 degraus assumidos
cerca de 10/19/27,1/34,39% das vezes. Contra perda
assumida de 50%, teto assumido do subcontratado de
0/5/10/25% deixa vão de 50/45/40/25% com a
principal, e controle nominal de 100% lê 58,32%
efetivo após repasse, visibilidade e alcance de
intervenção assumidos.

Reading: depth is paid for out of the work,
clauses and payment attenuate down the chain, and
concentration is the worst case. Consequences for
the plan: tier depth and margin stacking, chain
failure surface, flow-down verified at the bottom,
payment lag and financing, share cap and minimum
count, replacement race, undisclosed-tier consent,
liability gap at the prime, and effective control,
all declared.

Leitura: a profundidade se paga do trabalho,
cláusulas e pagamento atenuam cadeia abaixo e
concentração é o pior caso. Consequências para o
plano: profundidade e empilhamento de margens,
superfície de falha da cadeia, repasse verificado
na base, defasagem de pagamento e financiamento,
teto de fração e contagem mínima, corrida da
substituição, consentimento de degraus não
declarados, vão de responsabilidade na principal e
controle efetivo, tudo declarado.

## Warranty: a warranty period is not a defect-free life / Garantia: período de garantia não é vida sem defeitos

Exact arithmetic on assumed premises, not a claim
about any real equipment or supplier.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre equipamento ou fornecedor real.

| Assumed period (months) / Período assumido (meses) | Latent defects caught, assumed discovery mean 24 months / Defeitos latentes capturados, descoberta média assumida de 24 meses | Wear-out failed, assumed Weibull shape 2 scale 60 months / Desgaste falhado, Weibull assumido forma 2 escala 60 meses |
|---:|---:|---:|
| 6 | 22.120% | 0.995% |
| 12 | 39.347% | 3.921% |
| 24 | 63.212% | 14.786% |
| 36 | 77.687% | 30.232% |
| 60 | 91.792% | 63.212% |

An assumed start lag of 3/6/12 months before
acceptance leaves 87.5/75/50 percent of an assumed
24-month period and catches only about 58.314/
52.763/39.347 percent of latent defects. Nominal
cover times assumed within-period 63.212 percent
times assumed claim acceptance 0.80 times assumed
non-exclusion 0.90 times assumed supplier solvency
0.95 reads about 43.237 percent effective. An
assumed exponential repair of mean 14 days lands
within an assumed 2/7/14/30/60 days only about
13.312/39.347/63.212/88.268/98.624 percent of the
time. At assumed recurrence probability 0.20, one
defect expects 1.25 repairs and needs a third about
4 percent of the time. An assumed 100 units at
assumed defect probability 0.05 expect 5 claims
(standard deviation about 2.179) and see at least
one about 99.408 percent of the time. At an assumed
Poisson mean of 3 claims, claims exceed an assumed
cap of 2/5/10 about 57.681/8.392/0.029 percent of
the time. An assumed 0.5 failures a year at assumed
mean repair 14 days still costs 7.0 downtime days a
year, about 98.082 percent availability, and an
assumed 2 a year costs 28.0 days, about 92.329
percent. Extending an assumed 24 to 36 months
catches about 14.475 percent more latent defects,
and 36 to 60 about 14.105 percent more.

Defasagem assumida de início de 3/6/12 meses antes
do aceite deixa 87,5/75/50% de um período assumido
de 24 meses e captura só cerca de 58,314/52,763/
39,347% dos defeitos latentes. Cobertura nominal
vezes 63,212% assumidos dentro do período vezes
aceitação assumida da reclamação de 0,80 vezes não
exclusão assumida de 0,90 vezes solvência assumida
do fornecedor de 0,95 lê cerca de 43,237% efetivo.
Reparo exponencial assumido com média de 14 dias
chega dentro de 2/7/14/30/60 dias assumidos só
cerca de 13,312/39,347/63,212/88,268/98,624% das
vezes. Com probabilidade assumida de recorrência de
0,20, um defeito espera 1,25 reparos e pede um
terceiro cerca de 4% das vezes. Cem unidades
assumidas a probabilidade assumida de defeito de
0,05 esperam 5 reclamações (desvio-padrão de cerca
de 2,179) e veem pelo menos uma cerca de 99,408%
das vezes. Com média Poisson assumida de 3
reclamações, as reclamações excedem teto assumido
de 2/5/10 cerca de 57,681/8,392/0,029% das vezes.
Com 0,5 falhas assumidas por ano e reparo médio
assumido de 14 dias, ainda custam 7,0 dias de
indisponibilidade por ano, cerca de 98,082% de
disponibilidade, e 2 assumidas por ano custam 28,0
dias, cerca de 92,329%. Estender de 24 para 36
meses assumidos captura cerca de 14,475% a mais de
defeitos latentes, e de 36 para 60 cerca de 14,105%
a mais.

Reading: defects surface on their own clock, the
period only catches a fraction, and repair time is
still downtime. Consequences for the plan: period
against discovery/wear-out, start at acceptance,
effective cover, repair deadline with spare,
recurrence replacement, fleet claims, claim cap,
downtime in availability, and extension increment,
all declared.

Leitura: defeitos surgem no relógio deles, o período
só captura uma fração e tempo de reparo continua
indisponibilidade. Consequências para o plano:
período contra descoberta/desgaste, início no
aceite, cobertura efetiva, prazo de reparo com
reserva, troca por recorrência, reclamações da
frota, teto de reclamações, indisponibilidade na
disponibilidade e incremento da extensão, tudo
declarado.

## Acceptance testing: a passed test is not proven reliability / Teste de aceite: teste aprovado não é confiabilidade provada

Exact arithmetic on assumed premises, not a claim
about any real equipment or supplier.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre equipamento ou fornecedor real.

| Assumed trials with zero defects / Tentativas assumidas com zero defeitos | Defect-rate upper bound at assumed 95 percent / Limite superior da taxa de defeitos com 95% assumidos | Detection of an assumed 0.01 defect probability / Detecção de probabilidade assumida de defeito de 0,01 |
|---:|---:|---:|
| 10 | 25.887% | 9.562% |
| 30 | 9.503% | 26.030% |
| 100 | 2.951% | 63.397% |
| 300 | 0.994% | 95.096% |
| 1000 | 0.299% | 99.996% |

An assumed defect probability of 0.05 needs an
assumed 59 trials for assumed 95 percent detection
(299 at an assumed 0.01, 29 at an assumed 0.10).
Zero failures in an assumed 720/2160/8760 unit-hours
bounds mean time between failures below only at
about 240.3/721.0/2924.2 hours at assumed 95 percent
confidence, and an assumed 2160-hour soak still
passes about 11.533/64.921/89.763 percent of the
time at an assumed true 1000/5000/20000 hours.
Accepting with at most an assumed 1 defect in 50
still accepts an assumed defect rate of
0.01/0.02/0.05/0.10 about 91.056/73.577/27.943/3.379
percent of the time. At an assumed pass probability
of 0.5 an attempt, passing within an assumed 1/2/3/5
attempts reads 50/75/87.5/96.875 percent, and at an
assumed 0.8 it reads 80/96/99.2/99.968 percent. An
assumed exponential punch-item closure of mean 30
days closes within an assumed 30/60/90/180 days only
about 63.212/86.466/95.021/99.752 percent of the
time. An assumed 720 hours at an assumed acceleration
factor of 2/5/10 claims 1440/3600/7200 equivalent
hours, halving if the true factor is half. Nominal
100 percent times assumed condition coverage of 70
percent times assumed representativeness of 80
percent times assumed independence of 90 percent
reads 50.4 percent effective assurance.

Probabilidade assumida de defeito de 0,05 pede 59
tentativas assumidas para detecção assumida de 95%
(299 com 0,01 assumido, 29 com 0,10 assumido). Zero
falhas em 720/2160/8760 horas-unidade assumidas
limita o tempo médio entre falhas abaixo só em cerca
de 240,3/721,0/2924,2 horas com confiança assumida de
95%, e soak assumido de 2160 horas ainda passa cerca
de 11,533/64,921/89,763% das vezes com
1000/5000/20000 horas verdadeiras assumidas. Aceitar
com no máximo 1 defeito assumido em 50 ainda aceita
taxa assumida de defeitos de 0,01/0,02/0,05/0,10
cerca de 91,056/73,577/27,943/3,379% das vezes. Com
probabilidade assumida de passar de 0,5 por
tentativa, passar dentro de 1/2/3/5 tentativas
assumidas lê 50/75/87,5/96,875%, e com 0,8 assumido
lê 80/96/99,2/99,968%. Fechamento exponencial
assumido de item pendente com média de 30 dias fecha
dentro de 30/60/90/180 dias assumidos só cerca de
63,212/86,466/95,021/99,752% das vezes. Setecentas e
vinte horas assumidas com fator assumido de
aceleração de 2/5/10 alegam 1440/3600/7200 horas
equivalentes, caindo pela metade se o fator
verdadeiro for metade. Cem por cento nominais vezes
cobertura assumida de condições de 70% vezes
representatividade assumida de 80% vezes
independência assumida de 90% lê 50,4% de garantia
efetiva.

Reading: a clean sample bounds, it does not prove;
retesting manufactures acceptance. Consequences for
the plan: sample against bound and detection, soak
against mean-time bound, both acceptance errors,
capped retests with failures recorded, punch-item
money retained, acceleration uncertainty, coverage
and representativeness, and effective assurance, all
declared.

Leitura: amostra limpa limita, não prova; retestar
fabrica aceitação. Consequências para o plano:
amostra contra limite e detecção, soak contra limite
de tempo médio, os dois erros de aceitação, teto de
retestes com falhas registradas, dinheiro retido por
item pendente, incerteza da aceleração, cobertura e
representatividade e garantia efetiva, tudo
declarado.

## Handover documentation: delivered documents are not operable knowledge / Documentação de entrega: documento entregue não é conhecimento operável

Exact arithmetic on assumed premises, not a claim
about any real site or supplier.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre sítio ou fornecedor real.

| Assumed items in the set / Itens assumidos no conjunto | All present at assumed 0.99 each / Todos presentes com 0,99 assumido cada | Expected missing / Faltantes esperados |
|---:|---:|---:|
| 20 | 81.791% | 0.2 |
| 50 | 60.501% | 0.5 |
| 100 | 36.603% | 1 |
| 200 | 13.398% | 2 |

At an assumed 0.95 present each, an assumed
100-item set is complete only about 0.592 percent
of the time. Assumed 95 percent present times
assumed 90 percent correct reads 85.5 percent
usable, with 9.5 percent present-but-wrong. At an
assumed change rate of 0.05 a month, an assumed
update lag of 1/3/6/12 months leaves an item stale
about 4.877/13.929/25.918/45.119 percent of the
time (about 69.881 percent at an assumed 0.10 a
month and 12 months). Retrieval with an assumed
exponential mean of 5/15/60 minutes succeeds
within an assumed 10 minutes only about
86.466/48.658/15.352 percent of the time, and
within an assumed 30 minutes about
99.752/86.466/39.347 percent. Losing every copy at
an assumed 0.10 loss each falls from 10 to 1 to
0.1 percent at an assumed 1/2/3 copies, but an
assumed 5 percent common cause floors it near 5
percent. Assumed annual readable probability of
0.95/0.98/0.99 leaves a document readable after an
assumed 10 years only about 59.874/81.707/90.438
percent of the time, and after an assumed 20 years
about 35.849/66.761/81.791 percent. Checking an
assumed 20/30/50 items detects an assumed 5
percent discrepancy rate only about
64.151/78.536/92.306 percent of the time, and
assumed 95 percent detection needs 59 checked
items (149 at an assumed 2 percent). Nominal 100
percent times assumed completeness of 90 percent
times assumed correctness of 90 percent times
assumed currency of 80 percent times assumed
findability of 85 percent reads 55.08 percent
effective operability.

Com 0,95 assumido presente cada, conjunto assumido
de 100 itens só está completo cerca de 0,592% das
vezes. Noventa e cinco por cento assumidos
presentes vezes 90% assumidos corretos lê 85,5%
utilizável, com 9,5% presente-mas-errado. Com taxa
assumida de mudança de 0,05 por mês, defasagem
assumida de atualização de 1/3/6/12 meses deixa o
item desatualizado cerca de
4,877/13,929/25,918/45,119% das vezes (cerca de
69,881% com 0,10 assumido por mês e 12 meses).
Recuperação com média exponencial assumida de
5/15/60 minutos sucede dentro de 10 minutos
assumidos só cerca de 86,466/48,658/15,352% das
vezes, e dentro de 30 minutos assumidos cerca de
99,752/86,466/39,347%. Perder todas as cópias com
perda assumida de 0,10 cada cai de 10 para 1 para
0,1% com 1/2/3 cópias assumidas, mas causa comum
assumida de 5% impõe piso perto de 5%.
Probabilidade anual assumida de legibilidade de
0,95/0,98/0,99 deixa o documento legível após 10
anos assumidos só cerca de 59,874/81,707/90,438%
das vezes, e após 20 anos assumidos cerca de
35,849/66,761/81,791%. Conferir 20/30/50 itens
assumidos detecta taxa assumida de discrepância
de 5% só cerca de 64,151/78,536/92,306% das vezes,
e detecção assumida de 95% pede 59 itens
conferidos (149 com 2% assumidos). Cem por cento
nominais vezes completude assumida de 90% vezes
correção assumida de 90% vezes atualidade assumida
de 80% vezes localizabilidade assumida de 85% lê
55,08% de operabilidade efetiva.

Reading: a delivered set can be incomplete, wrong,
stale, unfindable, jointly lost or unreadable, and
each factor multiplies the rest down. Consequences
for the plan: missing items named, field-checked
correctness, maximum update lag with a stale mark,
timed retrieval, copies in independent fates, open
formats with scheduled migration, and effective
operability, all declared.

Leitura: conjunto entregue pode estar incompleto,
errado, desatualizado, não localizável, perdido em
conjunto ou ilegível, e cada fator multiplica os
demais para baixo. Consequências para o plano:
faltantes nomeados, correção conferida em campo,
defasagem máxima com marca de desatualizado,
recuperação cronometrada, cópias em destinos
independentes, formatos abertos com migração
programada e operabilidade efetiva, tudo declarado.

## Calibration traceability: a calibrated label is not a traceable measurement / Rastreabilidade de calibração: selo de calibrado não é medição rastreável

Exact arithmetic on assumed premises, not a claim
about any real laboratory or instrument.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre laboratório ou instrumento real.

| Assumed links / Elos assumidos | Root-sum-square at assumed 10 ns a link / Raiz da soma dos quadrados com 10 ns assumidos por elo | Worst-case linear sum / Soma linear de pior caso |
|---:|---:|---:|
| 1 | 10 ns | 10 ns |
| 2 | 14.142 ns | 20 ns |
| 3 | 17.321 ns | 30 ns |
| 5 | 22.361 ns | 50 ns |
| 10 | 31.623 ns | 100 ns |

An assumed coverage factor of 2 doubles the
three-link figure to about 34.641 ns. One dominant
link rules the chain: an assumed 30 ns link beside
four assumed 10 ns links holds about 69.231
percent of the variance (total about 36.056 ns);
halving the four small links cuts the total only
about 12.29 percent, halving the dominant link
about 30.66 percent. At an assumed drift of 2 ns a
month, an assumed 6/12/24-month interval ends at
12/24/48 ns of drift (mean 6/12/24 ns), and
against an assumed 20 ns tolerance the instrument
spends 0/about 16.667/about 58.333 percent of the
interval out of tolerance; holding end-of-interval
drift within that tolerance caps the interval at an
assumed 40/20/10/4 months for assumed drift rates
of 0.5/1/2/5 ns a month. At an assumed 1,000
measurements a day, assumed 90/180/365-day
intervals put 90,000/180,000/365,000 past
measurements under suspicion when an
out-of-tolerance finding lands, about half of them
expected affected if the failure time is uniform.
With an assumed tolerance of 100 units and assumed
calibration uncertainty of 10 units, a unit truly
at 110 is accepted about 15.866 percent of the
time against the bare limit, about 2.275 percent
with a one-uncertainty guard band and about 0.135
percent with two, while a conforming unit truly at
90 is then accepted only about 15.866 percent of
the time under the two-uncertainty band. Assumed
uncertainty of 50 units against the assumed 100
tolerance leaves a two-uncertainty guard band of
zero acceptance width. Assumed turnaround of
14/30/60 days against an assumed 365-day interval
is about 3.694/7.595/14.118 percent of the cycle
unavailable without a spare or a staggered fleet.
Assumed out-of-tolerance probability of 0.02 a
calibration over an assumed 50/100 instruments
leaves at least one out of tolerance about
63.583/86.738 percent of the time (about
92.306/99.408 percent at an assumed 0.05). Nominal
100 percent times assumed chain completeness of
90 percent times assumed in-date share of 85
percent times assumed within-tolerance share of
80 percent reads 61.2 percent effective
traceability.

Fator de cobertura assumido de 2 dobra o caso de
três elos para cerca de 34,641 ns. Um elo
dominante manda na cadeia: elo assumido de 30 ns
ao lado de quatro assumidos de 10 ns detém cerca
de 69,231% da variância (total cerca de
36,056 ns); reduzir à metade os quatro elos
pequenos corta o total só cerca de 12,29%,
reduzir o dominante cerca de 30,66%. Com deriva
assumida de 2 ns por mês, intervalo assumido de
6/12/24 meses termina com deriva de 12/24/48 ns
(média de 6/12/24 ns) e, contra tolerância
assumida de 20 ns, o instrumento passa 0/cerca de
16,667/cerca de 58,333% do intervalo fora de
tolerância; manter a deriva de fim de intervalo
dentro dessa tolerância limita o intervalo a
40/20/10/4 meses assumidos para taxas assumidas
de 0,5/1/2/5 ns por mês. Com 1.000 medições por
dia assumidas, intervalos assumidos de
90/180/365 dias põem 90.000/180.000/365.000
medições passadas sob suspeita quando surge
achado fora de tolerância, cerca de metade
esperada afetada se o instante da falha for
uniforme. Com tolerância assumida de 100 unidades
e incerteza de calibração assumida de 10 unidades,
unidade verdadeiramente em 110 é aceita cerca de
15,866% das vezes contra o limite nu, cerca de
2,275% com banda de guarda de uma incerteza e
cerca de 0,135% com duas, enquanto unidade
conforme verdadeiramente em 90 só é aceita cerca
de 15,866% das vezes sob a banda de duas
incertezas. Incerteza assumida de 50 unidades
contra tolerância assumida de 100 deixa banda de
guarda de duas incertezas com largura de
aceitação zero. Retorno assumido de 14/30/60 dias
contra intervalo assumido de 365 dias é cerca de
3,694/7,595/14,118% do ciclo indisponível sem
sobressalente ou frota escalonada. Probabilidade
assumida de fora de tolerância de 0,02 por
calibração em 50/100 instrumentos assumidos deixa
pelo menos um fora de tolerância cerca de
63,583/86,738% das vezes (cerca de
92,306/99,408% com 0,05 assumido). Cem por cento
nominais vezes completude assumida da cadeia de
90% vezes parcela assumida dentro do prazo de 85%
vezes parcela assumida dentro da tolerância de
80% lê 61,2% de rastreabilidade efetiva.

Reading: a chain accumulates, one link dominates,
drift spends the interval, an out-of-tolerance
finding recalls it, and acceptance without a guard
band passes the border. Consequences for the plan:
chain link by link with coverage factor, dominant
link, measured drift and derived interval, recall
rule, declared guard band, spare or staggering,
fleet risk and effective traceability, all
declared.

Leitura: cadeia acumula, um elo domina, a deriva
gasta o intervalo, achado fora de tolerância o
recolhe e aceitação sem banda de guarda aprova a
fronteira. Consequências para o plano: cadeia elo
a elo com fator de cobertura, elo dominante,
deriva medida e intervalo derivado, regra de
recolhimento, banda de guarda declarada,
sobressalente ou escalonamento, risco da frota e
rastreabilidade efetiva, tudo declarado.

## Proficiency testing: passing one round is not a competent laboratory / Ensaio de proficiência: passar numa rodada não é laboratório competente

Exact arithmetic on assumed premises, not a claim
about any real laboratory or scheme.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre laboratório ou programa real.

| Assumed bias / Viés assumido | Warning |z| > 2 / Advertência |z| > 2 | Action |z| > 3 / Ação |z| > 3 |
|---:|---:|---:|
| 0 sigma | 4.550% | 0.270% |
| 0.5 sigma | 7.302% | 0.644% |
| 1 sigma | 16.001% | 2.278% |
| 1.5 sigma | 30.877% | 6.681% |
| 2 sigma | 50.003% | 15.866% |
| 3 sigma | 84.135% | 50.000% |

A single round has weak power: with an assumed warning
limit of |z| above 2 and action limit above 3, an
unbiased laboratory is warned about 4.550 percent and
acted on about 0.270 percent of rounds by chance alone,
while an assumed bias of 0.5/1/1.5/2 sigma is warned
only about 7.302/16.001/30.877/50.003 percent of rounds
and acted on about 0.644/2.278/6.681/15.866 percent. At
an assumed quarterly cadence, warning detection of an
assumed 0.5/1/2 sigma bias takes an expected about
13.695/6.250/2.000 rounds, about 41.086/18.749/6.000
months, and within an assumed 4 rounds succeeds only
about 26.161/50.214/93.752 percent of the time. An
unbiased laboratory collects at least one warning in an
assumed 4/12/20 rounds about 16.995/42.811/60.598
percent of the time, and at least one action about
1.076/3.192/5.263 percent. With an assumed 5/10/20/50
participants the consensus standard error is about
0.447/0.316/0.224/0.141 sigma, inflating the unbiased
warning rate to about 6.789/5.653/5.096/4.767 percent.
An assumed share of 0.05/0.10/0.20/0.30 of results at an
assumed +5 sigma shifts the plain mean by 0.25/0.5/1/1.5
sigma and inflates the plain spread to about
1.479/1.803/2.236/2.5 sigma, so the outlying result
reads z of about 3.212/2.496/1.789/1.4 and at the
assumed 0.20 share no longer even warns. If every
laboratory shares an assumed +2 sigma bias, consensus
z-scores warn only about 4.550 percent, where an
independent reference value warns about 50.003 percent.
An assumed assessment sigma of 0.5/0.8/1.25/2 times the
true spread warns an unbiased laboratory about
31.731/10.960/1.242/0.006 percent of rounds. With
assumed true spread of 1 unit and assumed reference
expanded uncertainty of 0.2 units, claimed expanded
uncertainty of 2/1/0.5 units fails |En| at most 1 about
4.550/31.023/59.207 percent of rounds, while an assumed
padded claim of 4 fails only about 0.007 percent.
Assumed artefact drift of 0.5/1/2 sigma across a round
inflates total spread to about 1.010/1.041/1.155 sigma.
With an assumed 20 laboratories each joining with
assumed probability 0.8, all have joined at least once
after an assumed 1/2/3/4 rounds only about
1.153/44.200/85.160/96.848 percent of the time. Nominal
100 percent times assumed participation of 90 percent
times assumed timely corrective action of 80 percent
times assumed independent reference share of 75 percent
reads 54 percent effective proficiency.

Uma rodada tem poder fraco: com limite assumido de
advertência de |z| acima de 2 e de ação acima de 3,
laboratório sem viés é advertido cerca de 4,550% e sofre
ação cerca de 0,270% das rodadas só por acaso, enquanto
viés assumido de 0,5/1/1,5/2 sigma só é advertido cerca
de 7,302/16,001/30,877/50,003% das rodadas e sofre ação
cerca de 0,644/2,278/6,681/15,866%. Com cadência
trimestral assumida, detectar por advertência viés
assumido de 0,5/1/2 sigma leva em expectativa cerca de
13,695/6,250/2,000 rodadas, cerca de 41,086/18,749/6,000
meses, e dentro de 4 rodadas assumidas só sucede cerca
de 26,161/50,214/93,752% das vezes. Laboratório sem viés
acumula pelo menos uma advertência em 4/12/20 rodadas
assumidas cerca de 16,995/42,811/60,598% das vezes, e
pelo menos uma ação cerca de 1,076/3,192/5,263%. Com
5/10/20/50 participantes assumidos, o erro-padrão do
consenso é cerca de 0,447/0,316/0,224/0,141 sigma,
inflando a taxa de advertência sem viés para cerca de
6,789/5,653/5,096/4,767%. Parcela assumida de
0,05/0,10/0,20/0,30 dos resultados em +5 sigma assumidos
desloca a média simples em 0,25/0,5/1/1,5 sigma e infla
a dispersão simples para cerca de 1,479/1,803/2,236/2,5
sigma, de modo que o resultado discrepante lê z de cerca
de 3,212/2,496/1,789/1,4 e, com parcela assumida de
0,20, nem adverte mais. Se todo laboratório compartilha
viés assumido de +2 sigma, os z de consenso advertem só
cerca de 4,550%, onde valor de referência independente
adverte cerca de 50,003%. Sigma assumido de avaliação de
0,5/0,8/1,25/2 vezes a dispersão verdadeira adverte
laboratório sem viés cerca de 31,731/10,960/1,242/0,006%
das rodadas. Com dispersão verdadeira assumida de 1
unidade e incerteza expandida de referência assumida de
0,2 unidades, incerteza expandida declarada de 2/1/0,5
unidades reprova em |En| no máximo 1 cerca de
4,550/31,023/59,207% das rodadas, enquanto declaração
inflada assumida de 4 só reprova cerca de 0,007%. Deriva
assumida do artefato de 0,5/1/2 sigma ao longo da rodada
infla a dispersão total para cerca de 1,010/1,041/1,155
sigma. Com 20 laboratórios assumidos, cada um entrando
com probabilidade assumida de 0,8, todos entraram pelo
menos uma vez após 1/2/3/4 rodadas assumidas só cerca de
1,153/44,200/85,160/96,848% das vezes. Cem por cento
nominais vezes participação assumida de 90% vezes ação
corretiva tempestiva assumida de 80% vezes parcela
assumida de referência independente de 75% lê 54% de
proficiência efetiva.

Reading: one round barely tests, detection takes
rounds, repetition flags the innocent, consensus is
uncertain and blind to common bias, contamination
masks itself, and who sets sigma sets the pass rate.
Consequences for the plan: power and rounds to
detection, flag denominator, robust estimator,
independent reference, declared assessment sigma, En
audit, artefact stability, coverage and effective
proficiency, all declared.

Leitura: uma rodada mal testa, a detecção leva
rodadas, a repetição sinaliza o inocente, o consenso
é incerto e cego ao viés comum, a contaminação se
mascara e quem define o sigma define a aprovação.
Consequências para o plano: poder e rodadas até
detecção, denominador de sinalizações, estimador
robusto, referência independente, sigma de avaliação
declarado, auditoria En, estabilidade do artefato,
cobertura e proficiência efetiva, tudo declarado.

## Measurement system: repeatability is not reproducibility / Sistema de medição: repetibilidade não é reprodutibilidade

Exact arithmetic on assumed premises, not a claim
about any real instrument, operator or site.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre instrumento, operador ou sítio real.

| Assumed operator sigma / Sigma assumido do operador | Total sigma / Sigma total | Reproducibility variance / Variância de reprodutibilidade | Repeatability-only 95% coverage / Cobertura de 95% só com repetibilidade |
|---:|---:|---:|---:|
| 0 units / unidades | 1.000 | 0% | 95.000% |
| 0.5 units / unidades | 1.118 | 20% | 92.041% |
| 1 unit / unidade | 1.414 | 50% | 83.422% |
| 2 units / unidades | 2.236 | 80% | 61.925% |

With assumed repeatability sigma of 1 unit, an
assumed operator/site sigma of 0/0.5/1/2 units makes
total measurement sigma 1/1.118/1.414/2.236 units,
reproducibility is 0/20/50/80 percent of the
variance, and a nominal 95 percent interval built
only on repeatability covers only about
95/92.041/83.422/61.925 percent. With assumed
operator sigma of 1 unit, the mean of an assumed
1/4/16/100 repeats by the same operator still has
sigma about 1.414/1.118/1.031/1.005 units against a
naive repeatability-only claim of 1/0.5/0.25/0.1,
floored at the operator sigma; spreading an assumed
4 repeats each over an assumed 1/2/4/10 operators
instead gives about 1.118/0.791/0.559/0.354 units.
Against an assumed tolerance width of 20/10/6
units, the assumed 6-sigma spread at total sigma
1/1.414/2.236 units consumes 30/42.426/67.082,
60/84.853/134.164 and 100/141.421/223.607 percent of
tolerance. With assumed part sigma of 5 units,
distinct categories read about 7.05/4.985/3.153,
truncated to 7/4/3, at gauge sigma 1/1.414/2.236
units. At an assumed 9/29/99/299 degrees of freedom
the variance estimate carries relative standard
error of about 47.140/26.261/14.213/8.179 percent
and the sigma estimate about
23.570/13.131/7.107/4.089 percent. Comparing two
operators with an assumed 2/5/10/30 repeats each
detects an assumed true difference of 1 unit only
about 17.007/41.788/57.943/75.535 percent of the
time. An assumed rounding step of 0.1/0.5/1/2 units
inflates total sigma to about
1.000/1.010/1.041/1.155 units and is about
0.083/2.041/7.692/25 percent of the variance. With
assumed part variance of 25 square units, gauge
variance of 1/2/5 square units shrinks a regression
slope to about 0.962/0.926/0.833 of its true value,
and an item truly 0/0.5/1/2 total sigma inside a
limit is still measured outside about
50/30.854/15.866/2.275 percent of the time. Nominal
100 percent times assumed crossed-design share of
70 percent times assumed independent-site share of
80 percent times assumed current-study share of 75
percent reads 42 percent effective measurement
assurance.

Com sigma de repetibilidade assumido de 1 unidade,
sigma assumido de operador/sítio de 0/0,5/1/2
unidades faz o sigma total de medição de
1/1,118/1,414/2,236 unidades, a reprodutibilidade é
0/20/50/80% da variância e intervalo nominal de 95%
construído só sobre repetibilidade cobre só cerca de
95/92,041/83,422/61,925%. Com sigma assumido de
operador de 1 unidade, a média de 1/4/16/100
repetições assumidas do mesmo operador ainda tem
sigma de cerca de 1,414/1,118/1,031/1,005 unidades
contra alegação ingênua só de repetibilidade de
1/0,5/0,25/0,1, com piso no sigma do operador;
espalhar 4 repetições assumidas por operador entre
1/2/4/10 operadores assumidos dá cerca de
1,118/0,791/0,559/0,354 unidades. Contra largura de
tolerância assumida de 20/10/6 unidades, a dispersão
assumida de 6 sigma com sigma total de
1/1,414/2,236 unidades consome 30/42,426/67,082,
60/84,853/134,164 e 100/141,421/223,607% da
tolerância. Com sigma assumido da peça de 5
unidades, categorias distintas leem cerca de
7,05/4,985/3,153, truncadas a 7/4/3, com sigma do
medidor de 1/1,414/2,236 unidades. Com 9/29/99/299
graus de liberdade assumidos, a estimativa de
variância carrega erro-padrão relativo de cerca de
47,140/26,261/14,213/8,179% e a de sigma cerca de
23,570/13,131/7,107/4,089%. Comparar dois operadores
com 2/5/10/30 repetições assumidas cada detecta
diferença verdadeira assumida de 1 unidade só cerca
de 17,007/41,788/57,943/75,535% das vezes. Passo de
arredondamento assumido de 0,1/0,5/1/2 unidades
infla o sigma total para cerca de
1,000/1,010/1,041/1,155 unidades e é cerca de
0,083/2,041/7,692/25% da variância. Com variância
assumida da peça de 25 unidades quadradas, variância
do medidor de 1/2/5 unidades quadradas encolhe
inclinação de regressão para cerca de
0,962/0,926/0,833 do valor verdadeiro, e item
verdadeiramente a 0/0,5/1/2 sigma total dentro do
limite ainda é medido fora cerca de
50/30,854/15,866/2,275% das vezes. Cem por cento
nominais vezes parcela assumida de desenho cruzado
de 70% vezes parcela assumida de sítios independentes
de 80% vezes parcela assumida de estudo atual de 75%
lê 42% de garantia efetiva de medição.

Reading: one operator repeating proves repeatability
only; reproducibility hides until operators and sites
change, averaging the same hands floors at their
bias, and a gauge wider than its tolerance judges
nothing. Consequences for the plan: crossed design,
separate components, tolerance consumed, distinct
categories, degrees of freedom, operator-difference
power, resolution, attenuation, false rejection near
limits and effective assurance, all declared.

Leitura: um operador repetindo prova só
repetibilidade; a reprodutibilidade se esconde até
operadores e sítios mudarem, tirar média das mesmas
mãos tem piso no viés delas e medidor mais largo que
a tolerância nada julga. Consequências para o plano:
desenho cruzado, componentes separados, tolerância
consumida, categorias distintas, graus de liberdade,
poder contra diferença entre operadores, resolução,
atenuação, rejeição falsa perto de limites e garantia
efetiva, tudo declarado.

## Control chart: in control is not in tolerance / Carta de controle: em controle não é dentro da tolerância

Exact arithmetic on assumed premises, not a claim
about any real station, residual or network.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre estação, resíduo ou rede real.

| Assumed shift / Deslocamento assumido | Detect per point / Detecção por ponto | Expected points to detect / Pontos esperados até detectar | Detect within 24 points / Detecção em 24 pontos |
|---:|---:|---:|---:|
| 0.5 sigma | 0.644% | 155.22 | 14.368% |
| 1 sigma | 2.278% | 43.89 | 42.483% |
| 1.5 sigma | 6.681% | 14.97 | 80.977% |
| 2 sigma | 15.866% | 6.30 | 98.417% |
| 3 sigma | 50% | 2 | 100% |

An assumed 3-sigma individuals chart false-alarms about
0.270 percent of points, an in-control run length of
about 370.4 points; assumed limits of 2/2.5/3.5 sigma
false-alarm about 4.550/1.242/0.047 percent with run
lengths about 22.0/80.5/2149.3. An assumed sustained
shift of 0.5/1/1.5/2/3 sigma is caught per point only
about 0.644/2.278/6.681/15.866/50 percent of the time,
expected detection after about
155.22/43.89/14.97/6.30/2 points, and within an assumed
24 points only about 14.368/42.483/80.977/98.417/100
percent. Assumed subgroups of 1/4/9/16 catch an assumed
1-sigma shift about 2.278/15.866/50/84.134 percent per
subgroup. Assumed 10/50/100 stations charted hourly
expect about 0.648/3.240/6.480 false alarms a day, at
least one on about 47.734/96.100/99.848 percent of
days, and assumed 5/10/20 charts per station raise the
any-chart false-alarm rate per point to about
1.343/2.667/5.263 percent. Run rules add per-window
false rates of about 0.781 percent (8 points one side),
0.306 percent (2 of 3 beyond 2 sigma one side) and
0.553 percent (4 of 5 beyond 1 sigma one side), with
overlapping windows making the union larger than the
3-sigma rate alone. A baseline sigma estimate at an
assumed 0.8/0.9/1.1/1.2 times the true sigma reads
false alarms of about 1.640/0.693/0.097/0.032 percent;
an assumed baseline of 20/50/100/300 points
underestimates sigma by more than an assumed 10 percent
about 26.880/16.110/7.970/0.723 percent of the time.
Charting means of consecutive correlated samples as if
independent, at assumed autocorrelation of
0.3/0.5/0.8/0.9, makes the false-alarm rate about
2.771/8.326/31.731/49.130 percent instead of 0.270. An
assumed ramp of 0.05/0.1/0.25 sigma per point is
detected after an expected about 30.45/18.43/9.31
points, at a shift already reading about
1.523/1.843/2.328 sigma. A centred process with assumed
tolerance half-width of 2/3/4/6 sigma still puts about
4.550/0.270/0.006/0.000 percent outside tolerance,
centred capability about 0.667/1/1.333/2. Nominal 100
percent times assumed charted-station share of 85
percent times assumed adequate-baseline share of 80
percent times assumed acted-on-alarm share of 75
percent reads 51 percent effective monitoring.

Carta de indivíduos assumida de 3 sigma dá alarme falso
em cerca de 0,270% dos pontos, comprimento de corrida
em controle de cerca de 370,4 pontos; limites assumidos
de 2/2,5/3,5 sigma dão alarme falso de cerca de
4,550/1,242/0,047% com comprimentos de corrida de cerca
de 22,0/80,5/2149,3. Deslocamento sustentado assumido
de 0,5/1/1,5/2/3 sigma só é pego por ponto cerca de
0,644/2,278/6,681/15,866/50% das vezes, detecção
esperada após cerca de 155,22/43,89/14,97/6,30/2
pontos, e dentro de 24 pontos assumidos só cerca de
14,368/42,483/80,977/98,417/100%. Subgrupos assumidos
de 1/4/9/16 pegam deslocamento assumido de 1 sigma
cerca de 2,278/15,866/50/84,134% por subgrupo.
10/50/100 estações assumidas cartadas de hora em hora
esperam cerca de 0,648/3,240/6,480 alarmes falsos por
dia, pelo menos um em cerca de 47,734/96,100/99,848%
dos dias, e 5/10/20 cartas assumidas por estação elevam
a taxa de alarme falso de qualquer carta por ponto a
cerca de 1,343/2,667/5,263%. Regras de sequência somam
taxas falsas por janela de cerca de 0,781% (8 pontos de
um lado), 0,306% (2 de 3 além de 2 sigma de um lado) e
0,553% (4 de 5 além de 1 sigma de um lado), com janelas
sobrepostas fazendo a união maior que a taxa de 3 sigma
sozinha. Estimativa de sigma da linha de base a
0,8/0,9/1,1/1,2 vezes assumidas o sigma verdadeiro lê
alarme falso de cerca de 1,640/0,693/0,097/0,032%;
linha de base assumida de 20/50/100/300 pontos
subestima o sigma em mais de 10% assumidos cerca de
26,880/16,110/7,970/0,723% das vezes. Cartar médias de
amostras consecutivas correlacionadas como se
independentes, com autocorrelação assumida de
0,3/0,5/0,8/0,9, faz a taxa de alarme falso de cerca de
2,771/8,326/31,731/49,130% em vez de 0,270%. Rampa
assumida de 0,05/0,1/0,25 sigma por ponto só é
detectada após cerca de 30,45/18,43/9,31 pontos
esperados, com deslocamento já lendo cerca de
1,523/1,843/2,328 sigma. Processo centrado com meia-
largura de tolerância assumida de 2/3/4/6 sigma ainda
põe cerca de 4,550/0,270/0,006/0,000% fora da
tolerância, capacidade centrada de cerca de
0,667/1/1,333/2. Cem por cento nominais vezes parcela
assumida de estações cartadas de 85% vezes parcela
assumida de linha de base adequada de 80% vezes parcela
assumida de alarmes com ação de 75% lê 51% de
monitoramento efetivo.

Reading: a 3-sigma chart rarely false-alarms per
point yet stays nearly blind to small sustained
shifts, fleet multiplicity makes false alarms
routine, short baselines and ignored autocorrelation
move the limits, slow ramps are caught only after
they have grown, and none of it says whether output
is inside tolerance. Consequences for the plan:
limit width with false-alarm rate and run length,
power and delay against a stated shift, subgroup
and interval, fleet alarm budget, run-rule rates,
baseline size, autocorrelation handling, ramp
delay, capability separate from control and
effective monitoring, all declared.

Leitura: carta de 3 sigma raramente dá alarme falso
por ponto, mas fica quase cega a deslocamentos
pequenos sustentados, a multiplicidade da frota
torna alarme falso rotina, linhas de base curtas e
autocorrelação ignorada movem os limites, rampas
lentas só são pegas depois de crescerem e nada
disso diz se a saída está dentro da tolerância.
Consequências para o plano: largura do limite com
taxa de alarme falso e comprimento de corrida,
poder e atraso contra deslocamento declarado,
subgrupo e intervalo, orçamento de alarmes da
frota, taxas das regras de sequência, tamanho da
linha de base, tratamento de autocorrelação, atraso
de rampa, capacidade separada do controle e
monitoramento efetivo, tudo declarado.

## EWMA/CUSUM: memory detects small shifts slowly / EWMA/CUSUM: a memória detecta deslocamentos pequenos devagar

Exact arithmetic on assumed premises, not a claim
about any real station, residual or network.

Aritmética exata sobre premissas assumidas, sem
afirmar nada sobre estação, resíduo ou rede real.

| Assumed lambda / Lambda assumido | Steady sigma / Sigma estacionário | Mean age (points) / Idade média (pontos) | Points to 90% of step / Pontos até 90% do degrau | Steady exceedance, 0.5-sigma shift / Excedência estacionária, deslocamento de 0,5 sigma |
|---:|---:|---:|---:|---:|
| 0.05 | 0.160 | 19 | 44.89 | 54.875% |
| 0.1 | 0.229 | 9 | 21.85 | 20.595% |
| 0.2 | 0.333 | 4 | 10.32 | 6.681% |
| 0.4 | 0.500 | 1.5 | 4.51 | 2.278% |
| 1 | 1 | 0 | 1 | 0.644% |

An EWMA with assumed lambda of 0.05/0.1/0.2/0.4/1
has steady sigma of about 0.160/0.229/0.333/0.500/1
point-sigma, mean data age of about 19/9/4/1.5/0
points, and its mean reaches 90 percent of a step
only after about 44.89/21.85/10.32/4.51/1 points.
In steady state at an assumed 3-EWMA-sigma limit,
an assumed sustained 0.5-sigma shift exceeds about
54.875/20.595/6.681/2.278/0.644 percent of points
and an assumed 1-sigma shift about
99.941/91.291/50/15.866/2.278 percent, but
consecutive EWMA points are correlated, so these
are not independent detection chances and 1/p is
not a run length. An assumed 0.5-sigma shift
mean-crosses the limit only at lambda 0.05, after
about 63.13 points, and never at lambda 0.1 or
above. At assumed lambda 0.1 the start-up sigma is
only about 43.59/58.64/80.70/93.72/99.26 percent of
steady after an assumed 1/2/5/10/20 points.
Assumed autocorrelation of 0.3/0.5/0.8/0.9 at
lambda 0.1 raises the steady false exceedance to
about 2.294/6.465/22.612/33.106 percent. About
90/59.05/34.87/9.85/0.97 percent of the EWMA
displacement remains an assumed 1/5/10/22/44 points
after the shift ends. CUSUM at assumed k of
0.25 sigma and h of 4 sigma crosses noise-free in
16/about 5.33/about 2.29 points for assumed shifts
of 0.5/1/2 sigma; at assumed k of 0.5 sigma an
assumed 0.5-sigma shift never crosses by drift.
A head start at h/2 halves crossing times.
Nominal 100 percent times assumed charted share of
90 percent times assumed tuned share of 80 percent
times assumed acted-on share of 75 percent reads
54 percent effective small-shift monitoring.

EWMA com lambda assumido de 0,05/0,1/0,2/0,4/1 tem
sigma estacionário de cerca de
0,160/0,229/0,333/0,500/1 sigma-ponto, idade média
dos dados de cerca de 19/9/4/1,5/0 pontos, e sua
média só alcança 90% de um degrau após cerca de
44,89/21,85/10,32/4,51/1 pontos. Em regime
estacionário com limite assumido de 3 sigma-EWMA,
deslocamento sustentado assumido de 0,5 sigma
excede cerca de 54,875/20,595/6,681/2,278/0,644%
dos pontos e deslocamento assumido de 1 sigma
cerca de 99,941/91,291/50/15,866/2,278%, mas pontos
EWMA consecutivos são correlacionados, logo isso
não é chance independente de detecção e 1/p não é
comprimento de corrida. Deslocamento assumido de
0,5 sigma só cruza o limite pela média com lambda
0,05, após cerca de 63,13 pontos, e nunca com
lambda 0,1 ou acima. Com lambda assumido de 0,1 o
sigma de partida é só cerca de
43,59/58,64/80,70/93,72/99,26% do estacionário após
1/2/5/10/20 pontos assumidos. Autocorrelação
assumida de 0,3/0,5/0,8/0,9 com lambda 0,1 eleva a
falsa excedência estacionária a cerca de
2,294/6,465/22,612/33,106%. Cerca de
90/59,05/34,87/9,85/0,97% do deslocamento EWMA
resta 1/5/10/22/44 pontos assumidos depois que o
deslocamento termina. CUSUM com k assumido de
0,25 sigma e h assumido de 4 sigma cruza sem ruído
em 16/cerca de 5,33/cerca de 2,29 pontos para
deslocamentos assumidos de 0,5/1/2 sigma; com k
assumido de 0,5 sigma deslocamento assumido de
0,5 sigma nunca cruza por deriva. Partida
adiantada em h/2 corta os tempos de cruzamento
pela metade. Cem por cento nominais vezes parcela
assumida cartada de 90% vezes parcela assumida
sintonizada de 80% vezes parcela assumida com ação
de 75% lê 54% de monitoramento efetivo de
deslocamentos pequenos.

Reading: memory buys small-shift visibility with
delay, tuning decides which shift can ever cross,
start-up and autocorrelation move the real limits,
and the chart echoes after repair. Consequences
for the plan: lambda with steady sigma, mean age
and step response, tuned shift with steady
exceedance and mean-crossing behaviour, start-up
limits, autocorrelation handling, echo and reset,
CUSUM k and h against the smallest shift that
must cross, restart head start and effective
monitoring, all declared.

Leitura: a memória compra visibilidade de
deslocamentos pequenos com atraso, a sintonia
decide qual deslocamento pode cruzar, partida e
autocorrelação movem os limites reais e a carta
ecoa depois do reparo. Consequências para o
plano: lambda com sigma estacionário, idade média
e resposta ao degrau, deslocamento sintonizado
com excedência estacionária e cruzamento da
média, limites de partida, tratamento de
autocorrelação, eco e reinício, k e h do CUSUM
contra o menor deslocamento que precisa cruzar,
partida adiantada no reinício e monitoramento
efetivo, tudo declarado.

## Acceptance sampling: an accepted lot is not a good lot / Amostragem de aceitação: lote aceito não é lote bom

Exact binomial arithmetic on assumed premises,
not a claim about any real lot or delivery.

Aritmética binomial exata sobre premissas
assumidas, sem afirmar nada sobre lote ou
entrega real.

| Assumed plan (n,c) / Plano assumido (n,c) | Accept at 1% defective / Aceita com 1% de defeitos | Accept at 2% / Aceita com 2% | Accept at 5% / Aceita com 5% | AOQL / AOQL |
|---:|---:|---:|---:|---:|
| (20,0) | 81.791% | 66.761% | 35.849% | 1.795% |
| (50,1) | 91.056% | 73.577% | 27.943% | 1.670% |
| (100,2) | 92.063% | 67.669% | 11.826% | 1.369% |
| (200,5) | 98.398% | 78.672% | 6.234% | 1.587% |
| (500,10) | 98.676% | 58.304% | 0.046% | 1.308% |

Assumed plans (n,c) of
(20,0)/(50,1)/(100,2)/(200,5)/(500,10) accept an assumed
1-percent-defective lot about
81.791/91.056/92.063/98.398/98.676 percent of the time
and an assumed 5-percent-defective lot about
35.849/27.943/11.826/6.234/0.046 percent; at an assumed
2 percent defective they accept about
66.761/73.577/67.669/78.672/58.304 percent, so (200,5)
is more lenient there than (100,2) despite double the
sample. A c=0 plan needs an assumed n of 299/149/59/29
for acceptance probability to fall to 5 percent at
assumed defect shares of 1/2/5/10 percent. With an
assumed lot of 1000, rectifying average total inspected
for (100,2) reads about 171.4/893.6/998.2 units at
assumed defect shares of 1/5/10 percent, and AOQL reads
about 1.795/1.670/1.369/1.587/1.308 percent for the five
plans. At an assumed 5 percent defective, inspector
sensitivity of an assumed 100/90/80/50 percent raises
(100,2) acceptance from about 11.826 to
16.716/23.214/54.219 percent; assumed false-positive
rates of 0/0.5/1/2 percent on an assumed 1-percent-
defective lot at assumed 90 percent sensitivity cut
acceptance to about 93.796/83.574/70.671/44.761 percent.
A mixture half clean and half assumed 10-percent-
defective (same assumed 5 percent mean) is accepted by
(100,2) about 50.097 percent against 11.826 percent
homogeneous, and an assumed 90/10 mixture of 1/41
percent defective about 82.856 percent. Nominal 100
percent times assumed sampled share of 90 percent times
assumed truly-random share of 85 percent times assumed
acted-on share of 80 percent reads 61.2 percent
effective lot screening.

Planos assumidos (n,c) de
(20,0)/(50,1)/(100,2)/(200,5)/(500,10) aceitam lote
assumido com 1% de defeitos cerca de
81,791/91,056/92,063/98,398/98,676% das vezes e lote
assumido com 5% de defeitos cerca de
35,849/27,943/11,826/6,234/0,046%; com 2% assumidos de
defeitos aceitam cerca de
66,761/73,577/67,669/78,672/58,304%, logo (200,5) é mais
leniente ali que (100,2) apesar do dobro da amostra.
Plano c=0 precisa de n assumido de 299/149/59/29 para a
probabilidade de aceitação cair a 5% com parcelas
assumidas de defeito de 1/2/5/10%. Com lote assumido de
1000, o total médio inspecionado retificador de (100,2)
lê cerca de 171,4/893,6/998,2 unidades com parcelas
assumidas de defeito de 1/5/10%, e o AOQL lê cerca de
1,795/1,670/1,369/1,587/1,308% nos cinco planos. Com 5%
assumidos de defeitos, sensibilidade do inspetor
assumida de 100/90/80/50% eleva a aceitação de (100,2)
de cerca de 11,826% para 16,716/23,214/54,219%; taxas
assumidas de falso positivo de 0/0,5/1/2% em lote
assumido com 1% de defeitos e sensibilidade assumida de
90% cortam a aceitação para cerca de
93,796/83,574/70,671/44,761%. Mistura metade limpa e
metade com 10% assumidos de defeitos (mesma média
assumida de 5%) é aceita por (100,2) cerca de 50,097%
contra 11,826% homogêneo, e mistura assumida 90/10 de
1/41% de defeitos cerca de 82,856%. Cem por cento
nominais vezes parcela assumida amostrada de 90% vezes
parcela assumida realmente aleatória de 85% vezes
parcela assumida com ação de 80% lê 61,2% de triagem
efetiva de lotes.

Reading: the operating curve, not the accepted lot, is
the plan; c/n decides leniency, zero acceptance is
expensive proof, rectification pays in inspected units,
the inspector rewrites the defect share and clustering
breaks the binomial premise. Consequences for the plan:
n and c with operating curve, producer and consumer risk
points, zero-acceptance proof cost, rectifying total
inspected and AOQL, inspector sensitivity and false
positives, random sampling against clustering and
effective screening, all declared.

Leitura: a curva de operação, não o lote aceito, é o
plano; c/n decide a leniência, aceitação zero é prova
cara, retificação paga em unidades inspecionadas, o
inspetor reescreve a parcela de defeito e o agrupamento
quebra a premissa binomial. Consequências para o plano:
n e c com curva de operação, pontos de risco do produtor
e do consumidor, custo de prova de aceitação zero, total
inspecionado retificador e AOQL, sensibilidade e falsos
positivos do inspetor, amostragem aleatória contra
agrupamento e triagem efetiva, tudo declarado.

## Double sampling: a smaller average sample is not the same plan / Amostragem dupla: amostra média menor não é o mesmo plano

Exact binomial arithmetic on assumed premises,
not a claim about any real lot or delivery.

Aritmética binomial exata sobre premissas
assumidas, sem afirmar nada sobre lote ou
entrega real.

| Assumed defective / Defeitos assumidos | Double accepts / Duplo aceita | Single (100,2) accepts / Simples (100,2) aceita | Second sample / Segunda amostra | ASN / Número médio | Curtailed ASN / Médio interrompido |
|---:|---:|---:|---:|---:|---:|
| 0.5% | 98.750% | 98.590% | 21.963% | 60.98 | 60.73 |
| 1% | 92.899% | 92.063% | 38.118% | 69.06 | 67.61 |
| 2% | 70.525% | 67.669% | 55.740% | 77.87 | 71.55 |
| 3% | 46.103% | 41.978% | 59.273% | 79.64 | 67.64 |
| 5% | 15.362% | 11.826% | 46.359% | 73.18 | 53.54 |
| 10% | 0.652% | 0.194% | 10.657% | 55.33 | 29.83 |

Assumed double plan (first sample 50, accept at
0 defects, reject at 3 or more, otherwise a
second sample of 50 and accept at 2 or fewer in
total) is more lenient than assumed single plan
(100,2) at every stated point and about 3.3
times as lenient at an assumed 10 percent
defective, so the average-sample saving bought
a different operating curve. Average sample
number saves about 39.02/30.94/22.13/20.36/
26.82/44.67 units against 100 at assumed
0.5/1/2/3/5/10 percent defective and peaks near
79.70 units at an assumed 2.83 percent, so the
saving is smallest in the indifference zone.
At an assumed 7-day second-sample delay the
expected delay reads about 2.668/3.902/3.245
days at assumed 1/2/5 percent defective.
Curtailment inspects bad lots least, so
curtailed data cannot estimate the defect
share. At an assumed 5 percent defective in
the first sample, a second sample from a sublot
with assumed 0/half/equal/double defect share
accepts about 54.053/28.087/15.362/8.513
percent of the time. An assumed
5-percent-defective lot accepted about 15.362
percent once is accepted at least once in an
assumed 2/3/5/10 independent re-presentations
about 28.364/39.368/56.565/81.134 percent of
the time. Nominal 100 percent times assumed
sampled share of 90 percent times assumed
pre-registered-plan share of 85 percent times
assumed acted-on share of 75 percent reads
57.375 percent effective staged screening.

Plano duplo assumido (primeira amostra 50,
aceita com 0 defeitos, rejeita com 3 ou mais,
senão segunda amostra de 50 e aceita com 2 ou
menos no total) é mais leniente que o plano
simples assumido (100,2) em todo ponto
declarado e cerca de 3,3 vezes mais leniente
com 10% assumidos de defeitos, logo a economia
de amostra média comprou outra curva de
operação. O número médio de amostra economiza
cerca de 39,02/30,94/22,13/20,36/26,82/44,67
unidades contra 100 com 0,5/1/2/3/5/10%
assumidos de defeitos e tem pico perto de
79,70 unidades com 2,83% assumidos, logo a
economia é menor na zona de indiferença. Com
atraso assumido de 7 dias da segunda amostra o
atraso esperado lê cerca de 2,668/3,902/3,245
dias com 1/2/5% assumidos de defeitos.
Interrupção antecipada inspeciona menos os
lotes ruins, logo dado interrompido não pode
estimar a parcela de defeito. Com 5% assumidos
de defeitos na primeira amostra, segunda
amostra de sublote com parcela assumida
0/metade/igual/dobro aceita cerca de
54,053/28,087/15,362/8,513% das vezes. Lote
assumido com 5% de defeitos aceito cerca de
15,362% uma vez é aceito pelo menos uma vez
em 2/3/5/10 reapresentações independentes
assumidas cerca de 28,364/39,368/56,565/
81,134% das vezes. Cem por cento nominais
vezes parcela assumida amostrada de 90% vezes
parcela assumida de plano pré-registrado de
85% vezes parcela assumida com ação de 75% lê
57,375% de triagem efetiva em estágios.

Reading: staged sampling saves units by
changing the operating curve, the saving
shrinks where the decision is hardest, the
second sample adds delay and a drawing rule
that can rewrite the plan, curtailment biases
estimation and re-presentation is optional
stopping. Consequences for the plan: both
operating curves, average sample number with
its maximum, second-sample probability and
expected delay, curtailment rule and estimation
ban, second-sample drawing rule,
re-presentation ban with lot identity and
effective staged screening, all declared.

Leitura: amostragem em estágios economiza
unidades mudando a curva de operação, a
economia encolhe onde a decisão é mais
difícil, a segunda amostra soma atraso e uma
regra de sorteio que pode reescrever o plano,
interrupção antecipada enviesa a estimação e
reapresentação é parada opcional.
Consequências para o plano: as duas curvas de
operação, número médio de amostra com seu
máximo, probabilidade da segunda amostra e
atraso esperado, regra de interrupção
antecipada e proibição de estimação, regra de
sorteio da segunda amostra, proibição de
reapresentação com identidade do lote e
triagem efetiva em estágios, tudo declarado.

## Sequential sampling: stopping when convinced is not a fixed sample / Amostragem sequencial: parar quando convence não é amostra fixa

Exact dynamic-programming arithmetic on
assumed premises, not a claim about any real
lot or delivery.

Aritmética exata por programação dinâmica
sobre premissas assumidas, sem afirmar nada
sobre lote ou entrega real.

| Assumed defective / Defeitos assumidos | Sequential accepts / Sequencial aceita | ASN / Número médio |
|---:|---:|---:|
| 0.5% | 99.670% | 89.37 |
| 1% | 97.114% | 112.55 |
| 2% | 73.828% | 155.58 |
| 3% | 35.727% | 145.13 |
| 5% | 4.990% | 78.66 |
| 10% | 0.058% | 29.57 |

Assumed sequential probability ratio test
between assumed 1-percent and assumed
5-percent defective at nominal assumed
producer and consumer risks of 5 percent each
puts the log-likelihood boundaries near
+/-2.944; each defect adds about 1.609 and
each good unit subtracts about 0.0412, so
acceptance alone needs 72 good units with no
defect while 2 defects inside the first 8
units already reject. Delivered producer risk
at an assumed 1 percent defective is about
2.886 percent, not the nominal 5, because the
coarse defect step overshoots the rejection
boundary (expected stopped log-likelihood
about 3.420 there and about 3.575 at an
assumed 5 percent, against the 2.944 boundary,
while acceptance overshoot is only about
-2.969). Average sample number peaks near
158.80 units at an assumed 2.30 percent
defective, against the smallest assumed fixed
plan meeting both nominal risks, n=181 with
acceptance number 4 (delivered risks about
3.633 and 4.916 percent). Truncation is a
different test: stopped at an assumed 100
units, about 49.373/63.431/27.875 percent of
lots at assumed 1/2/5 percent defective are
still undecided, and at an assumed 200 units
about 6.983/22.846/5.242 percent. Peeking
without sequential boundaries falsely rejects
an assumed 1-percent-defective lot about
26.876 percent of the time up to an assumed
100 units and about 31.110 percent up to an
assumed 200, against a nominal 5. Nominal 100
percent times assumed sampled share of 90
percent times assumed pre-registered-boundary
share of 80 percent times assumed acted-on
share of 75 percent reads 54 percent effective
sequential screening.

Teste sequencial assumido da razão de
probabilidades entre 1% e 5% assumidos de
defeitos, com riscos nominais assumidos de
produtor e consumidor de 5% cada, põe as
fronteiras de log-verossimilhança perto de
+/-2,944; cada defeito soma cerca de 1,609 e
cada unidade boa subtrai cerca de 0,0412, logo
aceitação sozinha exige 72 unidades boas sem
defeito enquanto 2 defeitos nas primeiras 8
unidades já rejeitam. O risco de produtor
entregue com 1% assumido de defeitos é cerca
de 2,886%, não os 5% nominais, porque o passo
grosso do defeito excede a fronteira de
rejeição (log-verossimilhança esperada na
parada cerca de 3,420 ali e cerca de 3,575 com
5% assumidos, contra a fronteira de 2,944,
enquanto o excesso na aceitação é só cerca de
-2,969). O número médio de amostra tem pico
perto de 158,80 unidades com 2,30% assumidos
de defeitos, contra o menor plano fixo
assumido que cumpre os dois riscos nominais,
n=181 com número de aceitação 4 (riscos
entregues cerca de 3,633% e 4,916%). Truncar é
outro teste: parado em 100 unidades assumidas,
cerca de 49,373/63,431/27,875% dos lotes com
1/2/5% assumidos de defeitos seguem indecisos,
e em 200 unidades assumidas cerca de
6,983/22,846/5,242%. Espiar sem fronteiras
sequenciais rejeita falsamente lote com 1%
assumido de defeitos cerca de 26,876% das
vezes até 100 unidades assumidas e cerca de
31,110% até 200 assumidas, contra 5% nominais.
Cem por cento nominais vezes parcela assumida
amostrada de 90% vezes parcela assumida de
fronteira pré-registrada de 80% vezes parcela
assumida com ação de 75% lê 54% de triagem
sequencial efetiva.

Reading: sequential sampling saves units where
the lot is clearly good or bad, delivered
risks differ from nominal ones by discrete
overshoot, truncation leaves a declared
undecided share and peeking without boundaries
inflates false rejection several times over.
Consequences for the plan: both defect shares,
nominal and delivered risks with overshoot,
average sample number with its maximum, the
fixed comparator, truncation cap with
undecided share and forced-decision rule,
peeking ban and effective sequential
screening, all declared.

Leitura: amostragem sequencial economiza
unidades onde o lote é claramente bom ou ruim,
riscos entregues diferem dos nominais pelo
excesso discreto de passo, truncamento deixa
parcela indecisa declarada e espiar sem
fronteiras infla a rejeição falsa várias
vezes. Consequências para o plano: as duas
parcelas de defeito, riscos nominais e
entregues com excesso de passo, número médio
de amostra com seu máximo, o comparador fixo,
teto de truncamento com parcela indecisa e
regra de decisão forçada, proibição de espiar
e triagem sequencial efetiva, tudo declarado.

## Variables sampling: measuring is cheaper until sigma is wrong / Amostragem por variáveis: medir é mais barato até o sigma errar

Exact normal arithmetic plus deterministic quadrature on
assumed premises, not a claim about any real lot or
delivery.

Aritmética normal exata mais quadratura determinística
sobre premissas assumidas, sem afirmar nada sobre lote ou
entrega real.

| Assumed defective / Defeitos assumidos | Known sigma n=24 / Sigma conhecido n=24 | Estimated sigma n=70 / Sigma estimado n=70 | Attributes 181/4 / Atributos 181/4 |
|---:|---:|---:|---:|
| 0.5% | 99.808% | 99.753% | 99.769% |
| 1% | 95.247% | 95.000% | 96.367% |
| 2% | 63.076% | 63.627% | 70.336% |
| 3% | 30.382% | 31.299% | 36.507% |
| 5% | 4.753% | 4.986% | 4.916% |
| 10% | 0.028% | 0.025% | 0.004% |

Assumed one-sided upper specification limit with assumed
normal quality index Q = (limit - mean) / sigma puts
assumed 1-percent and 5-percent defective lots at Q about
2.326 and 1.645. At assumed producer and consumer risks of
5 percent each, known sigma needs k about 1.986 and n
about 23.30, so n=24 delivers risks about 4.753 percent
each, against the assumed attributes plan n=181 with
acceptance number 4: measuring about 7.5 times cheaper
than counting, if sigma and shape are truly known.
Estimating sigma from the same sample raises the smallest
assumed plan to n=70 with k about 1.990, about 2.9 times
the known-sigma n and still about 2.6 times cheaper than
attributes, because s at n=24 wanders with coefficient of
variation about 14.74 percent and falls under 0.8 sigma
about 9.561 percent of the time, against about 8.51
percent and 0.863 percent at n=70. If true sigma is an
assumed 1.25 times the assumed sigma, a lot truly
5-percent defective is accepted about 60.879 percent of
the time by the known-sigma plan, not about 4.753, and a
lot at the nominal 1-percent distance is really about
3.137 percent defective yet accepted about 90.914 percent;
at an assumed 1.5 times, about 6.046 percent defective and
about 86.712 percent accepted. The same Q about 2.326 is
about 1.000 percent defective normal, about 1.449
logistic, about 1.499 t with 5 degrees of freedom, about
1.863 Laplace and 0 uniform, all scaled to unit variance.
Assumed measurement sigma of 0.3/0.5/1.0 times process
sigma cuts acceptance of an assumed 1-percent lot under
the unknown-sigma plan from 95.000 to about
88.122/68.368/4.992 percent. Nominal 100 percent times
assumed measured share of 90 percent times assumed sigma-
and-shape-verified share of 70 percent times assumed
acted-on share of 75 percent reads 47.25 percent effective
variables screening.

Limite superior unilateral assumido com índice de
qualidade normal assumido Q = (limite - média) / sigma põe
lotes assumidos com 1% e 5% de defeitos em Q cerca de
2,326 e 1,645. Com riscos assumidos de produtor e
consumidor de 5% cada, sigma conhecido exige k cerca de
1,986 e n cerca de 23,30, logo n=24 entrega riscos cerca
de 4,753% cada, contra o plano por atributos assumido
n=181 com número de aceitação 4: medir cerca de 7,5 vezes
mais barato que contar, se sigma e forma forem de fato
conhecidos. Estimar o sigma da mesma amostra eleva o menor
plano assumido para n=70 com k cerca de 1,990, cerca de
2,9 vezes o n de sigma conhecido e ainda cerca de 2,6
vezes mais barato que atributos, porque s com n=24 deriva
com coeficiente de variação cerca de 14,74% e cai abaixo
de 0,8 sigma cerca de 9,561% das vezes, contra cerca de
8,51% e 0,863% com n=70. Se o sigma verdadeiro for 1,25
vez assumida o sigma assumido, lote verdadeiramente com 5%
de defeitos é aceito cerca de 60,879% das vezes pelo plano
de sigma conhecido, não cerca de 4,753%, e lote na
distância nominal de 1% tem de fato cerca de 3,137% de
defeitos e ainda é aceito cerca de 90,914%; com 1,5 vez
assumida, cerca de 6,046% de defeitos e cerca de 86,712%
de aceitação. O mesmo Q cerca de 2,326 é cerca de 1,000%
de defeitos normal, cerca de 1,449% logística, cerca de
1,499% t com 5 graus de liberdade, cerca de 1,863% Laplace
e 0 uniforme, todas escaladas a variância unitária. Sigma
de medição assumido de 0,3/0,5/1,0 vez o sigma do processo
corta a aceitação de lote assumido com 1% pelo plano de
sigma desconhecido de 95,000% para cerca de
88,122/68,368/4,992%. Cem por cento nominais vezes parcela
assumida medida de 90% vezes parcela assumida com sigma e
forma verificados de 70% vezes parcela assumida com ação
de 75% lê 47,25% de triagem efetiva por variáveis.

Reading: variables sampling buys a several-fold smaller
sample with sigma and shape premises; estimating sigma
triples n, misspecified sigma or a heavier tail silently
rewrites the defect share, and gauge error rejects good
lots. Consequences for the plan: quality index with shape
premise, known- against estimated-sigma n with the
attributes comparator, misspecification acceptance,
measurement-error inflation and effective variables
screening, all declared.

Leitura: amostragem por variáveis compra amostra várias
vezes menor com premissas de sigma e forma; estimar o
sigma triplica o n, sigma mal especificado ou cauda mais
pesada reescreve em silêncio a parcela de defeitos, e erro
do instrumento rejeita lotes bons. Consequências para o
plano: índice de qualidade com premissa de forma, n com
sigma conhecido contra estimado com o comparador por
atributos, aceitação sob má especificação, inflação por
erro de medição e triagem efetiva por variáveis, tudo
declarado.

## Skip-lot inspection: inspecting fewer lots is not the same protection / Inspeção skip-lot: inspecionar menos lotes não é a mesma proteção

Exact binomial plus exact Markov-chain arithmetic on
assumed premises, not a claim about any real lot or
delivery.

Aritmética binomial exata mais cadeia de Markov exata
sobre premissas assumidas, sem afirmar nada sobre lote
ou entrega real.

| Assumed defective / Defeitos assumidos | Inspected share / Parcela inspecionada | Lot acceptance / Aceitação de lotes | Outgoing defect / Defeito de saída |
|---:|---:|---:|---:|
| 0.5% | 27.756% | 99.609% | 0.498% |
| 1% | 43.251% | 96.567% | 0.966% |
| 2% | 94.305% | 69.510% | 1.390% |
| 3% | 99.949% | 42.007% | 1.260% |
| 5% | 100.000% | 11.826% | 0.591% |
| 10% | 100.000% | 0.194% | 0.019% |

Assumed plan n=100 with acceptance number 2 on every
inspected lot, assumed qualification after 10
consecutive acceptances, in the skip phase an assumed 1
lot in 4 inspected at random, skipped lots pass
unexamined, any rejection returns to full inspection and
requalification, and rejected lots are assumed rectified
perfectly. In steady state the inspected share reads
about 27.756/43.251/94.305/99.949/100/100 percent at
assumed 0.5/1/2/3/5/10 percent defective: the nominal
1-in-4 saving is nearly delivered only at the best
assumed quality, because at an assumed 1 percent the
plan itself rejects about 7.937 percent of inspected
lots and each rejection knocks the stream out of the
skip phase for a fresh run of 10. Outgoing quality,
barely above full inspection in steady state, reads
about 0.498/0.966/1.390/1.260/0.591/0.019 percent,
because bad quality almost never stays qualified:
qualifying takes 10 straight acceptances, about 86.759
percent likely at an assumed 0.5 percent defective,
43.736 at 1, 2.013 at 2 and about 0.017 at 3. The
exposure is the transition: if quality shifts while
already in the skip phase to an assumed 2/3/5 percent
defective, the mean wait for the rejection that ends
skipping is about 12.372/6.894/4.537 lots against about
3.093/1.723/1.134 under full inspection, and the shift
survives 10 lots uncaught about 43.049/20.863/8.289
percent of the time against about 2.013/0.017/0.000; at
an assumed 1-in-10 rate a shift to 5 percent survives 10
lots about 39.730 percent of the time. Clustering breaks
the average: an assumed stream averaging 1 percent
defective as 1 lot in 10 at 10 percent and the rest
clean passes a bad lot about 0.194 percent of the time
under full inspection but about 75.049 percent in the
skip phase, for outgoing quality about 0.750 percent
against about 0.002. Predictable selection is no
selection: a bad lot routed to a skipped slot passes 100
percent of the time. Nominal 100 percent times assumed
verified-history share of 80 percent times assumed
random-unannounced-selection share of 70 percent times
assumed acted-on share of 75 percent reads 42 percent
effective skip-lot control.

Plano assumido n=100 com número de aceitação 2 em cada
lote inspecionado, qualificação assumida após 10
aceitações consecutivas, na fase de pulo 1 lote assumido
em 4 inspecionado ao acaso, lotes pulados passam sem
exame, qualquer rejeição volta à inspeção total e à
requalificação, e lotes rejeitados assumidos retificados
perfeitamente. Em regime, a parcela inspecionada lê
cerca de 27,756/43,251/94,305/99,949/100/100% com
0,5/1/2/3/5/10% assumidos de defeitos: a economia
nominal de 1 em 4 quase só é entregue na melhor
qualidade assumida, porque com 1% assumido o próprio
plano rejeita cerca de 7,937% dos lotes inspecionados e
cada rejeição tira o fluxo da fase de pulo por uma nova
sequência de 10. A qualidade de saída, pouco acima da
inspeção total em regime, lê cerca de
0,498/0,966/1,390/1,260/0,591/0,019%, porque qualidade
ruim quase nunca permanece qualificada: qualificar exige
10 aceitações seguidas, cerca de 86,759% prováveis com
0,5% assumido de defeitos, 43,736% com 1%, 2,013% com 2%
e cerca de 0,017% com 3%. A exposição é a transição: se
a qualidade muda já na fase de pulo para 2/3/5%
assumidos de defeitos, a espera média pela rejeição que
encerra o pulo é cerca de 12,372/6,894/4,537 lotes
contra cerca de 3,093/1,723/1,134 sob inspeção total, e
a mudança sobrevive 10 lotes sem ser pega cerca de
43,049/20,863/8,289% das vezes contra cerca de
2,013/0,017/0,000%; com taxa assumida de 1 em 10,
mudança para 5% sobrevive 10 lotes cerca de 39,730% das
vezes. Agrupamento quebra a média: fluxo assumido com
média de 1% de defeitos como 1 lote em 10 com 10% e o
resto limpo passa um lote ruim cerca de 0,194% das vezes
sob inspeção total, mas cerca de 75,049% na fase de
pulo, com qualidade de saída cerca de 0,750% contra
cerca de 0,002%. Seleção previsível não é seleção: lote
ruim direcionado a um espaço pulado passa 100% das
vezes. Cem por cento nominais vezes parcela assumida de
histórico verificado de 80% vezes parcela assumida de
seleção aleatória não anunciada de 70% vezes parcela
assumida com ação de 75% lê 42% de controle skip-lot
efetivo.

Reading: skip-lot buys inspection saving only while
quality stays good enough to remain qualified; steady-
state outgoing quality barely moves, but a shift while
qualified, clustered bad lots and predictable selection
pass almost unexamined. Consequences for the plan:
qualification rule and inspected fraction, steady-state
inspected share against quality, shift exposure while
qualified, between-lot clustering, random unannounced
selection and effective skip-lot control, all declared.

Leitura: skip-lot compra economia de inspeção só
enquanto a qualidade permanece boa o bastante para
continuar qualificada; a qualidade de saída em regime
quase não se move, mas mudança já qualificado, lotes
ruins agrupados e seleção previsível passam quase sem
exame. Consequências para o plano: regra de qualificação
e fração inspecionada, parcela inspecionada em regime
contra qualidade, exposição à mudança já qualificado,
agrupamento entre lotes, seleção aleatória não anunciada
e controle skip-lot efetivo, tudo declarado.

## Continuous sampling: inspecting a stream at a fraction is not inspecting it / Amostragem contínua: inspecionar um fluxo numa fração não é inspecioná-lo

Exact Markov-chain arithmetic on assumed premises, not
a claim about any real stream, line or delivery.

Aritmética exata de cadeia de Markov sobre premissas
assumidas, sem afirmar nada sobre fluxo, linha ou
entrega real.

| Assumed defective / Defeitos assumidos | Average inspected / Média inspecionada | Outgoing defect / Defeito de saída |
|---:|---:|---:|
| 0.1% | 10.459% | 0.090% |
| 0.5% | 12.492% | 0.438% |
| 1% | 15.516% | 0.845% |
| 2% | 23.378% | 1.532% |
| 5% | 59.084% | 2.046% |
| 10% | 95.567% | 0.443% |

Assumed CSP-1-style rule: 100-percent inspection until
an assumed 50 consecutive units show no defect, then an
assumed fraction 0.1 inspected at random, any sampled
defect returns to 100 percent and a fresh clearance
run, found defects assumed removed. The average
fraction inspected reads about 10.459/12.492/15.516/
23.378/59.084/95.567 percent at assumed 0.1/0.5/1/2/
5/10 percent defective, never the nominal 10, because
every sampled defect buys a fresh clearance run whose
expected length grows from about 51.3 units at an
assumed 0.1 percent to about 65.3 at 1, 87.3 at 2 and
239.9 at 5. Outgoing quality reads about 0.090/0.438/
0.845/1.532/2.046/0.443 percent: at an assumed 1
percent defective about 84.5 percent of defects pass,
because in the sampling phase 9 units in 10 are never
looked at, and the outgoing curve peaks at an AOQL of
about 2.157 percent near an assumed 4.075 percent
incoming, so the plan bounds the worst average, not
the defect share at good quality. At an assumed 1
percent, clearance 10/50/200 gives average inspected
about 10.942/15.516/45.335 percent and outgoing about
0.891/0.845/0.547 percent, while a clearance run itself
succeeds only about 77.831/60.501/36.417/7.694 percent
of the time at assumed 0.5/1/2/5 percent. Fraction
trades harder: at an assumed 1 percent, fraction
0.5/0.1/0.02 gives average inspected about 62.305/
15.516/3.263 percent and outgoing about 0.377/0.845/
0.967 percent, and expected defects passed before one
is sampled is (1-f)/f, about 1/3/9/19/49 at assumed
fraction 0.5/0.25/0.1/0.05/0.02 whatever the defect
share. A shift while already sampling is the exposure:
at assumed fraction 0.1 a shift to an assumed 2/5/10
percent defective waits on average about 500/200/100
units for the sampled defect that ends sampling,
against about 50/20/10 under 100-percent inspection,
and survives 100 units uncaught about 81.857/60.577/
36.603 percent of the time; an assumed burst of 20
consecutive defects escapes sampling entirely about
12.158 percent of the time at assumed fraction 0.1 and
about 0.317 percent at 0.25. Imperfect detection
flatters the plan: at an assumed 1 percent defective,
inspector sensitivity of an assumed 90/50 percent
lowers average inspected to about 14.866/12.492
percent while outgoing rises to about 0.866/0.938
percent, because missed defects count toward
clearance. Nominal 100 percent times assumed random-
selection share of 80 percent times assumed burst-
monitoring share of 70 percent times assumed acted-on
share of 75 percent reads 42 percent effective
continuous-sampling control.

Regra assumida estilo CSP-1: inspeção de 100% até 50
unidades assumidas consecutivas sem defeito, depois
fração assumida de 0,1 inspecionada ao acaso, qualquer
defeito amostrado volta a 100% e a nova liberação,
defeitos encontrados assumidos removidos. A fração
média inspecionada lê cerca de 10,459/12,492/15,516/
23,378/59,084/95,567% com 0,1/0,5/1/2/5/10% assumidos
de defeitos, nunca os 10 nominais, porque cada defeito
amostrado compra nova liberação cujo comprimento
esperado cresce de cerca de 51,3 unidades com 0,1%
assumido para cerca de 65,3 com 1%, 87,3 com 2% e
239,9 com 5%. A qualidade de saída lê cerca de 0,090/
0,438/0,845/1,532/2,046/0,443%: com 1% assumido de
defeitos cerca de 84,5% dos defeitos passam, porque na
fase de amostragem 9 em 10 unidades nunca são olhadas,
e a curva de saída tem pico AOQL de cerca de 2,157%
perto de 4,075% assumidos de entrada, de modo que o
plano limita a pior média, não a parcela de defeitos em
qualidade boa. Com 1% assumido, liberação 10/50/200 dá
média inspecionada de cerca de 10,942/15,516/45,335% e
saída de cerca de 0,891/0,845/0,547%, enquanto uma
liberação em si só tem sucesso cerca de 77,831/60,501/
36,417/7,694% das vezes com 0,5/1/2/5% assumidos. A
fração troca mais forte: com 1% assumido, fração
0,5/0,1/0,02 dá média inspecionada de cerca de 62,305/
15,516/3,263% e saída de cerca de 0,377/0,845/0,967%, e
os defeitos esperados que passam antes de um ser
amostrado são (1-f)/f, cerca de 1/3/9/19/49 com fração
assumida de 0,5/0,25/0,1/0,05/0,02 qualquer que seja a
parcela de defeitos. Mudança já amostrando é a
exposição: com fração assumida de 0,1, mudança para
2/5/10% assumidos de defeitos espera em média cerca de
500/200/100 unidades pelo defeito amostrado que encerra
a amostragem, contra cerca de 50/20/10 sob inspeção de
100%, e sobrevive 100 unidades sem ser pega cerca de
81,857/60,577/36,603% das vezes; rajada assumida de 20
defeitos consecutivos escapa totalmente da amostragem
cerca de 12,158% das vezes com fração assumida de 0,1 e
cerca de 0,317% com 0,25. Detecção imperfeita bajula o
plano: com 1% assumido de defeitos, sensibilidade do
inspetor assumida de 90/50% baixa a média inspecionada
para cerca de 14,866/12,492% enquanto a saída sobe para
cerca de 0,866/0,938%, porque defeitos perdidos contam
para a liberação. Cem por cento nominais vezes parcela
assumida de seleção aleatória de 80% vezes parcela
assumida de monitoramento de rajadas de 70% vezes
parcela assumida com ação de 75% lê 42% de controle
efetivo de amostragem contínua.

Reading: continuous sampling bounds the worst outgoing
average while letting most defects pass at good
quality; the average inspected is set by clearance
runs, not by the nominal fraction, and shifts, bursts
and missed defects exploit the sampling phase.
Consequences for the plan: clearance number and
sampling fraction, average fraction inspected against
quality, outgoing quality with AOQL, defects passed
before sampling catches one, shift and burst exposure,
inspector sensitivity and effective continuous-
sampling control, all declared.

Leitura: amostragem contínua limita a pior média de
saída deixando a maioria dos defeitos passar em
qualidade boa; a média inspecionada é definida pelas
liberações, não pela fração nominal, e mudanças,
rajadas e defeitos perdidos exploram a fase de
amostragem. Consequências para o plano: número de
liberação e fração, fração média inspecionada contra
qualidade, qualidade de saída com AOQL, defeitos que
passam antes da amostragem pegar um, exposição a
mudança e rajada, sensibilidade do inspetor e controle
efetivo de amostragem contínua, tudo declarado.

## Chain sampling: borrowing clean history is not a larger sample / Amostragem em cadeia: histórico limpo emprestado não é amostra maior

Exact binomial arithmetic on assumed premises, not
a claim about any real lot, supplier or delivery.

Aritmética binomial exata sobre premissas assumidas,
sem afirmar nada sobre lote, fornecedor ou entrega
real.

| Assumed defective / Defeitos assumidos | Acceptance / Aceitação | Outgoing defect / Defeito de saída |
|---:|---:|---:|
| 0.1% | 99.992% | 0.099% |
| 0.5% | 99.798% | 0.496% |
| 1% | 99.230% | 0.987% |
| 2% | 97.204% | 1.934% |
| 5% | 86.812% | 4.319% |
| 10% | 65.803% | 6.547% |
| 20% | 34.209% | 6.808% |

Assumed ChSP-1-style rule: sample an assumed n=5 units from
each lot, accept on zero defects, reject on two or more,
accept on exactly one only if the previous assumed i=3
samples showed no defect, so acceptance is P0 + P1 * P0**i.
At assumed 0.1/0.5/1/2/5/10/20 percent defective acceptance
reads about 99.992/99.798/99.230/97.204/86.812/65.803/34.209
percent, between c=0 (about
99.501/97.525/95.099/90.392/77.378/59.049/32.768) and c=1
(about 99.999/99.975/99.902/99.616/97.741/91.854/73.728) on
the same assumed n=5, closer to c=1 at good quality and to
c=0 at bad quality only because clean history becomes rare.
With rectification of rejected lots in an assumed lot of
1,000, outgoing quality reads about
0.099/0.496/0.987/1.934/4.319/6.547/6.808 percent and peaks
at an AOQL of about 7.169 percent near an assumed 15.169
percent incoming: five units plus history bound almost
nothing. Chain length trades producer against consumer risk:
at an assumed 1 percent defective, i=0/1/3/10 accepts about
99.902/99.667/99.230/98.005 percent, and at an assumed 5
percent about 97.741/93.134/86.812/78.945; sample size is
the real lever, since at an assumed 5 percent n=3/5/10/20
accepts about 94.270/86.812/66.637/37.587 percent. History
is the exposure: the first lot after a shift to an assumed
5/10 percent defective, arriving with clean history, is
accepted about 97.741/91.854 percent of the time against
about 77.378/59.049 once history is broken, and a stream
averaging an assumed 1 percent as 1 lot in 10 at 10 percent
and the rest clean passes a bad lot about 91.854 percent of
the time on clean history against 59.049 under c=0. Lots
without recorded history have no chain to borrow: treating
missing history as clean silently converts the plan to c=1,
so history must come from the same process, recorded and
auditable. Imperfect detection flatters the plan: at an
assumed 1 percent defective, inspector sensitivity of an
assumed 90/50 percent raises acceptance to about
99.370/99.798 percent. Effective chain-sampling control
multiplies down: nominal 100 percent times assumed
recorded-history share of 80 percent times assumed
same-process share of 70 percent times assumed acted-on
share of 75 percent reads 42 percent effective.

Regra assumida estilo ChSP-1: amostrar n=5 unidades
assumidas de cada lote, aceitar com zero defeitos, rejeitar
com dois ou mais, aceitar com exatamente um só se as i=3
amostras assumidas anteriores não mostraram defeito, de modo
que a aceitação é P0 + P1 * P0**i. Com 0,1/0,5/1/2/5/10/20%
assumidos de defeitos, a aceitação lê cerca de
99,992/99,798/99,230/97,204/86,812/65,803/34,209%, entre c=0
(cerca de 99,501/97,525/95,099/90,392/77,378/59,049/32,768%)
e c=1 (cerca de
99,999/99,975/99,902/99,616/97,741/91,854/73,728%) no mesmo
n=5 assumido, mais perto de c=1 em qualidade boa e de c=0 em
qualidade ruim só porque histórico limpo fica raro. Com
retificação dos lotes rejeitados num lote assumido de 1.000,
a qualidade de saída lê cerca de
0,099/0,496/0,987/1,934/4,319/6,547/6,808% e tem pico AOQL
de cerca de 7,169% perto de 15,169% assumidos de entrada:
cinco unidades mais histórico quase nada limitam. O
comprimento da cadeia troca risco do produtor por risco do
consumidor: com 1% assumido de defeitos, i=0/1/3/10 aceita
cerca de 99,902/99,667/99,230/98,005%, e com 5% assumidos
cerca de 97,741/93,134/86,812/78,945%; o tamanho da amostra
é a alavanca real, pois com 5% assumidos n=3/5/10/20 aceita
cerca de 94,270/86,812/66,637/37,587%. O histórico é a
exposição: o primeiro lote após mudança para 5/10% assumidos
de defeitos, chegando com histórico limpo, é aceito cerca de
97,741/91,854% das vezes contra cerca de 77,378/59,049% com
histórico quebrado, e fluxo com média assumida de 1% como 1
lote em 10 com 10% e o resto limpo passa um lote ruim cerca
de 91,854% das vezes com histórico limpo contra 59,049% sob
c=0. Lotes sem histórico registrado não têm cadeia para
pegar emprestada: tratar histórico faltante como limpo
converte o plano silenciosamente em c=1, logo o histórico
deve vir do mesmo processo, registrado e auditável. Detecção
imperfeita bajula o plano: com 1% assumido de defeitos,
sensibilidade do inspetor assumida de 90/50% sobe a
aceitação para cerca de 99,370/99,798%. Controle efetivo de
amostragem em cadeia multiplica para baixo: 100% nominais
vezes parcela assumida de histórico registrado de 80% vezes
parcela assumida de mesmo processo de 70% vezes parcela
assumida com ação de 75% lê 42% efetivo.

Reading: chain sampling softens the c=0 plan at good
quality by spending past clean samples, but five units
plus history bound almost nothing, and a shift or a
clustered bad lot arriving on clean history is accepted
almost as under c=1. Consequences for the plan: sample
size and chain length, acceptance beside c=0 and c=1,
outgoing quality with AOQL, clean-history shift and
clustering exposure, missing-history treatment,
inspector sensitivity and effective chain-sampling
control, all declared.

Leitura: a amostragem em cadeia suaviza o plano c=0 em
qualidade boa gastando amostras limpas passadas, mas
cinco unidades mais histórico quase nada limitam, e
mudança ou lote ruim agrupado chegando com histórico
limpo é aceito quase como sob c=1. Consequências para
o plano: tamanho de amostra e comprimento da cadeia,
aceitação ao lado de c=0 e c=1, qualidade de saída com
AOQL, exposição a mudança e agrupamento com histórico
limpo, tratamento de histórico faltante, sensibilidade
do inspetor e controle efetivo de amostragem em cadeia,
tudo declarado.

## Switching rules: earned severity is not needed severity / Regras de comutação: severidade conquistada não é severidade necessária

Exact binomial acceptance per mode plus a finite
Markov chain over modes, on assumed premises, not a
claim about any real lot, supplier or delivery.

Aceitação binomial exata por modo mais cadeia de
Markov finita sobre os modos, sobre premissas
assumidas, sem afirmar nada sobre lote, fornecedor
ou entrega real.

| Assumed defective / Defeitos assumidos | Overall acceptance / Aceitação geral | Average sample / Amostra média |
|---:|---:|---:|
| 0.1% | 99.981% | 20.056 |
| 0.5% | 99.563% | 21.299 |
| 1% | 98.356% | 24.640 |
| 2% | 91.821% | 35.731 |
| 5% | 36.171% | 49.965 |
| 10% | 4.811% | 50 |
| 20% | 0.037% | 50 |

Assumed simplified scheme: normal n=50, c=2;
tightened n=50, c=1; reduced n=20, c=1; normal to
tightened on 2 rejections in the last 5 lots, normal
to reduced after 10 consecutive accepted lots,
tightened back to normal after 5 consecutive
accepted lots, 10 tightened lots without return
count as discontinuation modelled as restart to
normal, reduced back to normal on any rejection. At
assumed 0.1/0.5/1/2/5/10/20 percent defective,
acceptance reads normal about 99.998/99.794/98.618/
92.157/54.053/11.173/0.129 percent, tightened about
99.881/97.387/91.056/73.577/27.943/3.379/0.019 and
reduced about 99.981/99.553/98.314/94.010/73.584/
39.175/6.918, so reduced is more lenient than normal
at every quality, not only in sample size. Long-run
overall acceptance reads about 99.981/99.563/98.356/
91.821/36.171/4.811/0.037 percent with average
sample size about 20.056/21.299/24.640/35.731/
49.965/50/50 units: good quality earns reduced
inspection and roughly halves the sample, bad
quality is pushed into tightened and acceptance
falls well below the normal plan alone. The middle
is the exposure: at an assumed 2 percent defective
the long-run shares read about 45.885 percent
normal, 6.551 tightened and 47.564 reduced, because
10 consecutive normal acceptances still occur about
44.187 percent of the time from a given start
(87.011 at an assumed 1 percent, 0.213 at 5), so
reduced status is weak evidence of good quality.
Triggers lag: a specific 5-lot normal window
contains 2 or more rejections about 0.186/5.242/
75.774 percent of the time at assumed 1/2/5 percent
defective, and a supplier already in reduced
inspection whose quality shifts to an assumed
5 percent still has lots accepted about 73.584
percent of the time and remains in reduced after
5 such lots about 21.573 percent of the time (4.654
after 10); shifted to an assumed 10 percent the
first lot is accepted about 39.175 percent of the
time. Return from tightened is also slow: 5
consecutive tightened acceptances occur about
62.597/21.563/0.170 percent of the time from a given
start at assumed 1/2/5 percent, and failing to
return within 10 tightened lots (discontinuation)
reads about 9.411/49.949/99.216 percent, so at an
assumed 2 percent about half of tightened episodes
end in discontinuation rather than return. Clustered
defects break the binomial premise inside every
mode: a mixture half clean and half assumed
10-percent defective, same assumed 5 percent mean,
is accepted about 55.586 percent of the time under
normal against 54.053 homogeneous and about 51.689
under tightened against 27.943, and an assumed
90/10 mixture of 1/41 percent defective about 88.756
under normal. Imperfect detection flatters the
scheme: at an assumed 1 percent defective, inspector
sensitivity of an assumed 90/50 percent raises
long-run acceptance to about 98.659/99.563 percent
and lowers the average sample to about 23.84/21.299
units, because missed defects earn reduced status.
Effective switching control multiplies down: nominal
100 percent times assumed recorded-history share of
80 percent times assumed same-process share of 70
percent times assumed acted-on share of 75 percent
reads 42 percent effective.

Esquema simplificado assumido: normal n=50, c=2;
apertado n=50, c=1; reduzido n=20, c=1; normal para
apertado com 2 rejeições nos últimos 5 lotes, normal
para reduzido após 10 lotes aceitos consecutivos,
apertado de volta a normal após 5 lotes aceitos
consecutivos, 10 lotes apertados sem retorno contam
como descontinuação modelada como reinício para
normal, reduzido de volta a normal a qualquer
rejeição. Com 0,1/0,5/1/2/5/10/20% assumidos de
defeitos, a aceitação lê normal cerca de 99,998/
99,794/98,618/92,157/54,053/11,173/0,129%, apertado
cerca de 99,881/97,387/91,056/73,577/27,943/3,379/
0,019% e reduzido cerca de 99,981/99,553/98,314/
94,010/73,584/39,175/6,918%, de modo que o reduzido
é mais leniente que o normal em toda qualidade, não
só no tamanho da amostra. A aceitação geral de longo
prazo lê cerca de 99,981/99,563/98,356/91,821/
36,171/4,811/0,037% com tamanho médio de amostra de
cerca de 20,056/21,299/24,640/35,731/49,965/50/50
unidades: qualidade boa conquista inspeção reduzida
e corta a amostra mais ou menos pela metade,
qualidade ruim é empurrada para o apertado e a
aceitação cai bem abaixo do plano normal sozinho. O
meio é a exposição: com 2% assumidos de defeitos as
parcelas de longo prazo leem cerca de 45,885% normal,
6,551% apertado e 47,564% reduzido, porque 10
aceitações normais consecutivas ainda ocorrem cerca
de 44,187% das vezes a partir de um início dado
(87,011% com 1% assumido, 0,213% com 5%), logo status
reduzido é evidência fraca de qualidade boa. Os
gatilhos atrasam: janela normal específica de 5 lotes
contém 2 ou mais rejeições cerca de 0,186/5,242/
75,774% das vezes com 1/2/5% assumidos de defeitos, e
fornecedor já em inspeção reduzida cuja qualidade
muda para 5% assumidos ainda tem lotes aceitos cerca
de 73,584% das vezes e permanece em reduzido após 5
lotes assim cerca de 21,573% das vezes (4,654% após
10); mudando para 10% assumidos, o primeiro lote é
aceito cerca de 39,175% das vezes. O retorno do
apertado também é lento: 5 aceitações apertadas
consecutivas ocorrem cerca de 62,597/21,563/0,170%
das vezes a partir de um início dado com 1/2/5%
assumidos, e não retornar em 10 lotes apertados
(descontinuação) lê cerca de 9,411/49,949/99,216%, de
modo que com 2% assumidos cerca de metade dos
episódios apertados termina em descontinuação, não em
retorno. Defeitos agrupados quebram a premissa
binomial dentro de cada modo: mistura metade limpa e
metade com 10% assumidos de defeitos, mesma média
assumida de 5%, é aceita cerca de 55,586% das vezes
sob normal contra 54,053% homogêneo e cerca de
51,689% sob apertado contra 27,943%, e mistura
assumida 90/10 de 1/41% de defeitos cerca de 88,756%
sob normal. Detecção imperfeita bajula o esquema: com
1% assumido de defeitos, sensibilidade do inspetor
assumida de 90/50% sobe a aceitação de longo prazo
para cerca de 98,659/99,563% e baixa a amostra média
para cerca de 23,84/21,299 unidades, porque defeitos
perdidos conquistam status reduzido. Controle
efetivo de comutação multiplica para baixo: 100%
nominais vezes parcela assumida de histórico
registrado de 80% vezes parcela assumida de mesmo
processo de 70% vezes parcela assumida com ação de
75% lê 42% efetivo.

Reading: switching rules reward a clean run with
cheaper, more lenient inspection and punish
rejections with tighter inspection, but every
trigger lags the quality it reacts to, reduced
status at middling quality is common, and a shift
arriving in reduced inspection is accepted for
several lots before severity catches up.
Consequences for the plan: the three mode plans and
every trigger, acceptance by mode beside long-run
overall acceptance, mode shares and average sample
size, trigger lag after a shift in each mode, return
and discontinuation from tightened, clustering
inside each mode, inspector sensitivity and
effective switching control, all declared.

Leitura: as regras de comutação recompensam uma
sequência limpa com inspeção mais barata e leniente
e punem rejeições com inspeção mais apertada, mas
todo gatilho atrasa em relação à qualidade a que
reage, status reduzido em qualidade mediana é comum,
e mudança chegando em inspeção reduzida é aceita por
vários lotes antes de a severidade alcançar.
Consequências para o plano: os três planos de modo e
cada gatilho, aceitação por modo ao lado da
aceitação geral de longo prazo, parcelas dos modos e
tamanho médio de amostra, atraso dos gatilhos após
mudança em cada modo, retorno e descontinuação do
apertado, agrupamento dentro de cada modo,
sensibilidade do inspetor e controle efetivo de
comutação, tudo declarado.

## Finite-lot sampling: the binomial premise is not the lot / Amostragem de lote finito: a premissa binomial não é o lote

Exact hypergeometric acceptance (sampling without
replacement from a finite lot) beside the binomial
approximation used in the earlier sampling rounds,
on assumed premises, not a claim about any real
lot, supplier or delivery.

Aceitação hipergeométrica exata (amostragem sem
reposição de lote finito) ao lado da aproximação
binomial usada nas rodadas anteriores de
amostragem, sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor ou entrega real.

| Assumed defective / Defeitos assumidos | Binomial acceptance / Aceitação binomial | Exact N=100 / Exata N=100 | Exact N=500 / Exata N=500 | Exact N=1000 / Exata N=1000 |
|---:|---:|---:|---:|---:|
| 0.1% | 99.998% | 100% | 100% | 100% |
| 0.5% | 99.794% | 100% | 100% | 99.890% |
| 1% | 98.618% | 100% | 99.183% | 98.898% |
| 2% | 92.157% | 100% | 93.173% | 92.642% |
| 5% | 54.053% | 50.000% | 53.431% | 53.750% |
| 10% | 11.173% | 4.582% | 9.942% | 10.564% |
| 20% | 0.129% | 0.004% | 0.083% | 0.105% |

Assumed plan n=50, c=2 and assumed lot sizes
N=100/200/500/1000/10000, with the defective
count D the nearest integer to the assumed
percent of N. At assumed 0.1/0.5/1/2/5/10/20
percent defective the binomial acceptance reads
about 99.998/99.794/98.618/92.157/54.053/11.173/
0.129 percent, while the exact finite-lot
acceptance at an assumed N=100 reads 100/100/
100/100/50.000/4.582/0.004, at N=200 about 100/
100/100/95.099/52.367/8.001/0.037, at N=500
about 100/100/99.183/93.173/53.431/9.942/0.083
and at N=1000 about 100/99.890/98.898/92.642/
53.750/10.564/0.105. Two opposite errors hide in
one approximation: at good quality the binomial
understates acceptance, because a small lot
cannot hold a fractional defect -- at an assumed
N=100 and 2 percent defective D=2 equals the
acceptance number, so the lot is accepted with
certainty, not the binomial 92.157 percent; at
bad quality it overstates acceptance, because
sampling half the lot without replacement leaves
nowhere for defects to hide -- at an assumed 10
percent defective and N=100 exact acceptance is
about 4.582 percent against the binomial 11.173,
roughly 2.4 times lower. The finite-population
correction on the standard deviation,
sqrt((N-n)/(N-1)), reads about 0.412/0.711/
0.868/0.950/0.975 at assumed N=60/100/200/500/
1000 with n=50, so the binomial spread is only
honest once the sample is a small fraction of the
lot. Granularity is its own risk: at an assumed
N=100, n=50, c=2, acceptance steps through 100/
100/100/87.879/69.135/50.000/33.887/21.802/
13.433/7.975/4.582 percent as D runs 0 to 10, so
one defective unit moves acceptance by up to
about 19.1 percentage points and a
percent-defective specification finer than 1/N
names no possible lot. Rectification inherits
the finiteness: with rejected lots screened
completely, average total inspection at an
assumed N=500 reads about 53.7/80.7/259.6/455.3/
499.6 units at assumed 1/2/5/10/20 percent
defective and average outgoing quality about
0.893/1.677/2.404/0.895/0.015 percent, peaking at
an AOQL of about 1.383 percent at D=4 for N=100,
2.041 at D=8 for N=200 and 2.594 at D=44 for
N=1000 -- the same plan bounds outgoing quality
more tightly on a smaller lot only because
screening covers more of it, at an inspection
bill that approaches the whole lot. Sampling
with replacement, or resampling units already
inspected, wastes the finiteness: 50 draws with
replacement from an assumed N=60/100/200/500
cover only about 34.11/39.50/44.34/47.63
distinct units in expectation. Imperfect
detection still flatters the plan: at an assumed
N=200, D=10 (5 percent), inspector sensitivity
of an assumed 90/50 percent raises exact
acceptance from about 52.367 to about 60.142/
88.261 percent, and even a census of an assumed
N=100 with D=5 accepts on c=2 about 0.856/
50.000 percent of the time at assumed 90/50
percent sensitivity, so inspecting everything is
not finding everything. Effective finite-lot
control multiplies down: nominal 100 percent
times assumed recorded-lot-size share of 80
percent times assumed without-replacement share
of 70 percent times assumed acted-on share of 75
percent reads 42 percent effective. No value
states any real lot or supplier.

Reading: a percent-defective plan silently
assumes an infinite lot; on a small lot the same
plan is certain to accept at good quality,
far stricter than advertised at bad quality,
and one defective unit is a cliff, not a
rounding detail.
Consequences for the plan: lot size, sample size,
acceptance number and integer defective count,
exact acceptance beside the binomial
approximation, finite-population correction,
granularity, rectification inspection and
outgoing quality with AOQL, distinct units under
replacement, inspector sensitivity and effective
control, all declared.

Leitura: plano em porcentagem de defeitos assume
silenciosamente lote infinito; em lote pequeno o
mesmo plano aceita com certeza em boa qualidade,
é bem mais rigoroso que o anunciado em má
qualidade, e uma unidade defeituosa é penhasco,
não detalhe de arredondamento.
Consequências para o plano: tamanho do lote,
tamanho da amostra, número de aceitação e
contagem inteira de defeituosos, aceitação exata
ao lado da aproximação binomial, correção de
população finita, granularidade, inspeção de
retificação e qualidade de saída com AOQL,
unidades distintas sob reposição, sensibilidade
do inspetor e controle efetivo, tudo declarado.

## Stratified sampling: strata are not weights / Amostragem estratificada: estratos não são pesos

Exact design-variance arithmetic for a stratified
estimate of an overall defect rate (normal
approximation only where a threshold-crossing
probability is stated), on assumed premises, not
a claim about any real lot, supplier, region or
delivery.

Aritmética exata de variância do desenho para
estimativa estratificada de taxa geral de
defeitos (aproximação normal só onde se declara
probabilidade de cruzar limiar), sobre premissas
assumidas, sem afirmar nada sobre lote,
fornecedor, região ou entrega real.

| Assumed design / Desenho assumido | Allocation / Alocação | Standard error / Erro-padrão | Variance vs simple random / Variância vs aleatória simples |
|---|---:|---:|---:|
| Simple random / Aleatória simples | — | 1.664 pp | 100% |
| Proportional / Proporcional | 50/30/15/5 | 1.611 pp | 93.742% |
| Neyman | 34.44/29.08/22.63/13.85 | 1.444 pp | 75.352% |
| Equal, weighted / Igual, ponderada | 25/25/25/25 | 1.511 pp | 82.459% |

Assumed four strata with population weights
50/30/15/5 percent and assumed defect rates
1/2/5/20 percent, so the true overall rate is
2.85 percent, and an assumed total sample of
100 units. Simple random sampling reads a
standard error of about 1.664 percentage
points; proportional allocation (50/30/15/5
units) reads about 1.611, a variance about
93.742 percent of simple random; Neyman
allocation (about 34.44/29.08/22.63/13.85
units) reads about 1.444, variance about
75.352 percent; equal allocation (25 units
per stratum) with correct weights reads
about 1.511, variance about 82.459 percent,
beating proportional because it oversamples
the small bad stratum -- but the same equal
sample averaged without weights reads 7
percent against the true 2.85, so the
allocation is only as good as the weights
applied to it. The gain is bought with
heterogeneity, not with the word stratified:
with all strata at the same assumed rate
proportional stratification gains exactly
nothing, with mild assumed rates 2/3/4/5
percent its variance is about 99.706
percent of simple random, and only in an
extreme assumed case (1/1/1/80 percent,
overall 4.95) does it fall to about 36.993
percent, Neyman about 27.876. Neyman's gain
also assumes equal unit cost: at assumed
per-unit costs 1/1/2/4 the proportional
sample costs 130 units of budget, Neyman
about 164.173 and equal 200, and Neyman
scaled back to the proportional budget has
variance about 101.512 percent of
proportional -- the optimal allocation is
optimal only for the cost model declared.
Weights are a failure mode of their own:
dropping the smallest stratum (5 percent of
the population, 20 percent defective) and
renormalising reads about 1.947 percent, a
bias of about -0.903 percentage points no
sample size repairs; stale assumed weights
40/30/20/10 read 4 percent; equal weights
read 7 percent. The smallest stratum is
nearly unmeasured under proportional
allocation: 5 units at an assumed 20
percent defective show zero defects about
32.768 percent of the time and carry a
standard error of about 17.889 percentage
points, against about 0.378 percent and 8
points at 25 units, so an overall estimate
can look precise while the worst stratum
says almost nothing. Threshold decisions
inherit all of it: at the assumed true
2.85 percent, the estimate exceeds an
assumed 5 percent limit about 9.816/9.102/
6.831/7.738 percent of the time under
simple random/proportional/Neyman/equal
(normal approximation), and if every rate
doubles to an overall 5.7 percent the
estimate still falls below 5 about 38.135/
37.316/36.216 percent of the time under
simple random/proportional/Neyman.
Misclassified stratum labels erode the
gain: shuffling an assumed 10/30/50 percent
of labels toward the overall rate moves
proportional variance to about 94.931/
96.933/98.435 percent of simple random.
Imperfect detection scales every stratum
down together: inspector sensitivity of an
assumed 90/50 percent reads an overall
about 2.565/1.425 percent against the true
2.85, and no allocation repairs a detector
that misses half the defects. Effective
stratified control multiplies down: nominal
100 percent times assumed recorded-strata
share of 80 percent times assumed
within-stratum-random share of 70 percent
times assumed acted-on share of 75 percent
reads 42 percent effective. No value states
any real lot or supplier.

Reading: stratification pays only in
proportion to real heterogeneity between
strata, its optimal allocation is optimal
only for a declared cost model, and wrong
or missing weights bias the estimate in
ways no larger sample repairs.
Consequences for the plan: stratum
definitions and population weights, rates
or variances per stratum, allocation rule
and units per stratum, weighting applied,
per-unit costs at a fixed budget,
heterogeneity behind the claimed gain,
dropped-stratum and stale-weight bias,
smallest-stratum precision,
threshold-crossing probabilities,
misclassification, inspector sensitivity
and effective control, all declared.

Leitura: a estratificação só paga na
proporção da heterogeneidade real entre
estratos, sua alocação ótima só é ótima
para um modelo de custo declarado, e
pesos errados ou faltantes enviesam a
estimativa de jeitos que amostra maior
não repara.
Consequências para o plano: definições
dos estratos e pesos populacionais, taxas
ou variâncias por estrato, regra de
alocação e unidades por estrato,
ponderação aplicada, custos por unidade
em orçamento fixo, heterogeneidade por
trás do ganho alegado, viés de estrato
omitido e de peso velho, precisão do
menor estrato, probabilidades de cruzar
limiar, má classificação, sensibilidade
do inspetor e controle efetivo, tudo
declarado.

## Cluster sampling: units are not observations / Amostragem por conglomerados: unidades não são observações

Exact design-effect arithmetic for a cluster
sample of an overall defect rate (normal
approximation only where a threshold-crossing
probability is stated, exact binomial where a
two-point cluster model is stated), on assumed
premises, not a claim about any real lot,
supplier, site, region or delivery.

Aritmética exata de efeito do desenho para
amostra por conglomerados de taxa geral de
defeitos (aproximação normal só onde se declara
probabilidade de cruzar limiar, binomial exata
onde se declara modelo de conglomerados de dois
pontos), sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou
entrega real.

| Assumed design / Desenho assumido | Clusters / Conglomerados | Design effect / Efeito do desenho | Standard error / Erro-padrão | Effective units / Unidades efetivas |
|---|---:|---:|---:|---:|
| Simple random, 200 units / Aleatória simples, 200 unidades | — | 1.0 | 1.541 pp | 200 |
| Clusters of 10, rho=0.1 / Conglomerados de 10, rho=0,1 | 20 | 1.9 | 2.124 pp | 105.3 |
| Clusters of 20, rho=0.2 / Conglomerados de 20, rho=0,2 | 10 | 4.8 | 3.376 pp | 41.7 |
| Clusters of 50, rho=0.2 / Conglomerados de 50, rho=0,2 | 4 | 10.8 | 5.065 pp | 18.5 |
| Clusters of 20, rho=1 / Conglomerados de 20, rho=1 | 10 | 20.0 | 6.892 pp | 10 |

Assumed
    true defect rate 5 percent and an assumed
    sample of 200 units, so simple random sampling
    reads a standard error of about 1.541
    percentage points. The same 200 units taken as
    clusters of assumed size m with assumed
    intracluster correlation rho carry design
    effect 1 + (m - 1) rho: at assumed m=10 and
    rho=0.1 the design effect is 1.9, the standard
    error about 2.124 points and the effective
    sample about 105.3 units, not 200; at assumed
    m=20 and rho=0.2 the design effect is 4.8,
    the standard error about 3.376 points and the
    effective sample about 41.7 units; at assumed
    m=50 and rho=0.2 only 4 clusters carry the
    whole estimate, design effect 10.8, standard
    error about 5.065 points, effective sample
    about 18.5 units. Even a small assumed
    rho=0.01 is not free at large m: m=50 reads
    design effect 1.49. At the assumed extreme
    rho=1, where each cluster is homogeneous, the
    effective sample is exactly the number of
    clusters -- 10 clusters of 20 read a standard
    error of about 6.892 points however many units
    each cluster holds. Threshold decisions
    inherit the inflation: at the assumed true 5
    percent, the estimate exceeds an assumed 8
    percent limit about 2.579 percent of the time
    under simple random sampling, about 7.894 at
    assumed m=10/rho=0.1, about 18.713 at assumed
    m=20/rho=0.2 and about 27.681 at assumed
    m=50/rho=0.2 (normal approximation); if the
    true rate is an assumed 10 percent the
    estimate still falls below 8 about 17.289
    percent of the time under simple random
    sampling and about 33.348 at assumed
    m=20/rho=0.2. Precision targets price the
    clustering: a standard error of an assumed 1
    percentage point needs an effective sample of
    475 units, which is a raw sample of about
    902.5 units at assumed m=10/rho=0.1, about
    2,280 at m=20/rho=0.2 and about 5,130 at
    m=50/rho=0.2. Clustering is bought for cost,
    and the optimum is a cost statement: at an
    assumed budget of 1,000 cost units, an assumed
    20 units to reach a cluster and 1 per unit
    inspected, and assumed rho=0.1, sampling one
    unit per cluster reaches about 47.6 clusters
    and an effective sample of about 47.6 units,
    m=5 reads effective about 142.9, m=10 about
    175.4, m=13 about 179.1 (near the assumed
    optimum of about 13.416 units per cluster),
    m=20 about 172.4 and m=100 about 76.5 -- the
    cheapest unit is not the cheapest
    information, and past the optimum more units
    per cluster buy less precision at the same
    budget. The optimum moves with rho: at
    assumed rho=0.01/0.05/0.1/0.2/0.5 it reads
    about 44.497/19.494/13.416/8.944/4.472 units
    per cluster under the same assumed costs, so
    a cluster size chosen without a declared rho
    and cost ratio is a guess wearing a design.
    A two-point assumed cluster model shows the
    granularity: half of clusters at an assumed 0
    percent defective and half at an assumed 10
    percent (overall 5 percent, implied
    intracluster correlation about 0.053), sampled
    as 10 whole clusters of 20, the estimate moves
    in steps of exactly 1 percentage point, shows
    zero defects about 0.098 percent of the time
    against about 0.004 percent under simple
    random sampling of 200 units, and reads at or
    below 2 percent, and at or above 8 percent,
    about 5.469 percent of the time each, against
    about 2.645 and about 4.436 percent under
    simple random sampling. Unequal cluster sizes
    are a weighting failure of their own: assumed
    clusters of 10 units at 20 percent defective
    and 90 units at 2 percent, equally numerous,
    hold a true overall rate of 3.8 percent, but
    the unweighted mean of cluster rates reads 11
    percent. Few clusters also mean the precision
    itself is poorly measured: the relative
    standard deviation of a variance estimate
    from an assumed 4/10/20/40 clusters reads
    about 81.6/47.1/32.4/22.6 percent, so a design
    effect quoted from 4 clusters is itself a
    wide estimate. Losing one cluster is not
    losing one unit: with an assumed 10 clusters,
    nine at 1 percent defective and one at 41
    percent (overall 5 percent), dropping the
    worst cluster reads 1 percent and dropping a
    good one reads about 5.444 percent.
    Imperfect detection scales the whole design
    down together: inspector sensitivity of an
    assumed 90/50 percent reads an overall about
    4.5/2.5 percent against the true 5, and no
    cluster count repairs a detector that misses
    half the defects. Effective cluster control
    multiplies down: nominal 100 percent times
    assumed recorded-cluster share of 80 percent
    times assumed random-cluster-selection share
    of 70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.

Reading: a cluster sample's precision is set
by the number of clusters and the correlation
inside them, not by the unit count; its optimal
cluster size is optimal only for a declared
correlation and cost ratio, and unequal sizes
or a dropped cluster bias the estimate in ways
more units per cluster cannot repair.
Consequences for the plan: cluster definition
and count, units per cluster, intracluster
correlation and its estimation, selection
probability and weighting for unequal sizes,
cost to reach a cluster against cost per unit,
design effect and effective sample size,
threshold-crossing probabilities, precision-
target raw size, budget-optimal cluster size,
cluster granularity, weighting bias, variance-
estimate uncertainty, dropped-cluster
treatment, inspector sensitivity and effective
control, all declared.

Leitura: a precisão de uma amostra por
conglomerados é fixada pelo número de
conglomerados e pela correlação dentro deles,
não pela contagem de unidades; seu tamanho
ótimo de conglomerado só é ótimo para correlação
e razão de custos declaradas, e tamanhos
desiguais ou conglomerado omitido enviesam a
estimativa de jeitos que mais unidades por
conglomerado não reparam.
Consequências para o plano: definição e
contagem dos conglomerados, unidades por
conglomerado, correlação intraconglomerado e
sua estimação, probabilidade de seleção e
ponderação para tamanhos desiguais, custo de
alcançar um conglomerado contra custo por
unidade, efeito do desenho e tamanho efetivo
da amostra, probabilidades de cruzar limiar,
tamanho bruto para meta de precisão, tamanho
ótimo de conglomerado em orçamento,
granularidade dos conglomerados, viés de
ponderação, incerteza da estimativa de
variância, tratamento de conglomerado omitido,
sensibilidade do inspetor e controle efetivo,
tudo declarado.

## Systematic sampling: the interval is a hypothesis / Amostragem sistemática: o intervalo é uma hipótese

Exact enumeration over every random start of an
assumed ordered list (exact binomial where a
jittered block sample is stated), on assumed
premises, not a claim about any real lot,
supplier, site, region or delivery.

Enumeração exata sobre todos os inícios
aleatórios de uma lista ordenada assumida
(binomial exata onde se declara amostra de
bloco sorteado), sobre premissas assumidas, sem
afirmar nada sobre lote, fornecedor, sítio,
região ou entrega real.

| Assumed pattern / Padrão assumido | True rate / Taxa verdadeira | Estimates by start / Estimativas por início | SD over starts / Desvio-padrão sobre inícios | Variance vs simple random / Variância contra aleatória simples |
|---|---:|---|---:|---:|
| Period 10, one defective / Período 10, um defeituoso | 10% | 100% once, 0% nine times / 100% uma vez, 0% nove vezes | 30 pp | 100x |
| Period 5, one defective / Período 5, um defeituoso | 20% | 100% twice, 0% eight times / 100% duas vezes, 0% oito vezes | 40 pp | 100x |
| Period 20, two adjacent / Período 20, dois adjacentes | 10% | 50% twice, 0% eight times / 50% duas vezes, 0% oito vezes | 20 pp | 44.444x |
| Period 9, one defective / Período 9, um defeituoso | 11.2% | 11% or 12% / 11% ou 12% | 0.4 pp | 0.016x |
| Period 11, one defective / Período 11, um defeituoso | 9.1% | 9% or 10% / 9% ou 10% | 0.3 pp | 0.011x |
| Smooth trend / Tendência suave | mean 0.4995 / média 0,4995 | 0.495 to 0.504 / 0,495 a 0,504 | 0.002872 | about 0.01x / cerca de 0,01x |

    Exact enumeration over every random start of an
    assumed ordered list (exact binomial where a
    jittered block sample is stated), on assumed
    premises, not a claim about any real lot,
    supplier, site, region or delivery. Assumed
    list of 1,000 units, assumed sample of 100,
    interval 10, start uniform over the first 10
    positions. If the list hides a period equal to
    the interval -- assumed one defective in every
    10, true rate 10 percent -- the sample is all
    defective for 1 start in 10 and all clean for
    the other 9: the estimate reads 100 or 0
    percent, standard deviation over starts exactly
    30 percentage points, variance 100 times simple
    random sampling's assumed 3-point standard
    error, and against an assumed 8 percent limit
    a truly 10 percent list passes 90 percent of
    starts, where simple random sampling of 100
    passes only about 32.087 percent (exact
    binomial). Shorter periods alias the same way:
    assumed one defective in every 5 (true 20
    percent) reads 100 for 2 starts in 10 and 0
    otherwise, standard deviation 40 points; an
    assumed period of 20 with 2 adjacent defectives
    (true 10 percent) reads 50 for 2 starts and 0
    for 8, standard deviation 20 points; an assumed
    period of 15 (true 6.7 percent) reads 34 or 33
    for 2 starts and 0 for 8, standard deviation
    about 13.402 points. Periods coprime to the
    interval behave oppositely: assumed one
    defective in every 9 (true 11.2 percent) reads
    11 or 12 percent for every start, standard
    deviation 0.4 points, and every 11 (true 9.1
    percent) reads 9 or 10, standard deviation 0.3
    points -- the same design is 100 times worse
    or about 62 times better in variance than
    simple random sampling depending only on a
    period nobody declared. A smooth trend is the
    favourable extreme: assumed values rising
    evenly from 0 to about 1 across the list read
    a systematic mean between 0.495 and 0.504 for
    every start, standard deviation about 0.002872
    against simple random sampling's about
    0.028867, and an assumed first half clean and
    second half defective reads exactly 50 percent
    for every start. None of this is visible from
    inside one sample: under the period-10 pattern
    the realised sample is homogeneous, so any
    within-sample variance estimate reads 0 while
    the true standard deviation over starts is 30
    points, and a single systematic sample carries
    no design-based variance estimate at all. A
    fixed or predictable start is worse than a
    random one: inclusion probability is 100
    percent for the chosen phase and 0 for the
    other nine tenths of the list against a nominal
    10 percent, and whoever knows the start can
    place defectives in an unsampled phase and read
    exactly 0. Replicated starts repair the
    variance estimate and only part of the damage:
    splitting into an assumed 5 independent
    systematic subsamples under the period-10
    pattern cuts the standard deviation to about
    13.416 points and 10 subsamples to about 9.487,
    but the estimate still reads exactly 0 about
    59.049 and about 34.868 percent of the time.
    Jittering the position inside each block of 10
    removes the alias: one uniform random unit per
    block under the same period-10 pattern is
    exactly binomial with 100 trials at 10 percent,
    standard error 3 points, zero defectives about
    0.003 percent of the time and at most 5 percent
    defective about 5.758 percent. A list length
    not divisible by the interval changes the
    sample size by start: assumed 1,025 units at
    interval 10 read 103 units for 5 starts and 102
    for the other 5, so totals scaled by a nominal
    size misstate by about 1 percent before any
    defect is counted. Imperfect detection scales
    the whole design down together: inspector
    sensitivity of an assumed 90/50 percent reads
    an overall about 9/5 percent against the true
    10, and no interval repairs a detector that
    misses half the defects. Effective systematic
    control multiplies down: nominal 100 percent
    times assumed recorded-order share of 80
    percent times assumed random-start share of 70
    percent times assumed acted-on share of 75
    percent reads 42 percent effective. No value
    states any real lot or supplier.

Reading: a systematic sample's precision is set
by the relation between its interval and the
list's hidden period, not by its size; the same
design can be far worse or far better than
simple random sampling, one realised sample
cannot estimate its own variance, and a
predictable start hands the unsampled phases to
whoever arranges the list.
Consequences for the plan: interval and its
choice, random-start mechanism and
predictability, list ordering and known cycles,
estimate and standard deviation over starts,
aliasing periods, coprime-period and trend
behaviour, threshold-pass probability,
within-sample variance blindness, fixed-start
inclusion probabilities, replicated-start or
jittered-block repair, nondivisible-list
treatment, inspector sensitivity and effective
control, all declared.

Leitura: a precisão de uma amostra sistemática
é fixada pela relação entre seu intervalo e o
período oculto da lista, não pelo seu tamanho;
o mesmo desenho pode ser muito pior ou muito
melhor que a amostragem aleatória simples, uma
amostra realizada não estima a própria
variância, e início previsível entrega as fases
não amostradas a quem arranja a lista.
Consequências para o plano: intervalo e sua
escolha, mecanismo de início aleatório e
previsibilidade, ordenação da lista e ciclos
conhecidos, estimativa e desvio-padrão sobre os
inícios, períodos de aliasing, comportamento
sob período coprimo e tendência, probabilidade
de passar no limiar, cegueira da variância
dentro da amostra, probabilidades de inclusão
com início fixo, reparo por inícios replicados
ou bloco sorteado, tratamento de lista não
divisível, sensibilidade do inspetor e controle
efetivo, tudo declarado.


## Quota sampling: margins are not probabilities / Amostragem por cotas: margens não são probabilidades

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed fill / Preenchimento assumido | Margins / Margens | Reading / Leitura | True rate / Taxa verdadeira |
|---|---|---:|---:|
| Equal cells 25/25/25/25 / Células iguais 25/25/25/25 | perfect / perfeitas | 11% | 5.6% / 5,6% |
| Diagonal only / Só diagonais | perfect / perfeitas | 2% | 5.6% / 5,6% |
| Off-diagonal only / Só fora da diagonal | perfect / perfeitas | 20% | 5.6% / 5,6% |
| Interlocked joint, random within cell / Conjunta interligada, aleatória na célula | perfect / perfeitas | 5.6% / 5,6% (SE about 2.184 pp / EP cerca de 2,184 p.p.) | 5.6% / 5,6% |
| Relative availability 0.2, any n / Disponibilidade relativa 0,2, qualquer n | n/a | about 2.174% / cerca de 2,174% | 10% |
| Easy-part fill up to 80% of cell / Parte fácil até 80% da célula | perfect / perfeitas | 0% | 10% |
| Inaccessible 20% / Inacessíveis 20% | perfect / perfeitas | 2.5% / 2,5% | 8% (bound 2-22% / limite 2-22%) |

    Exact arithmetic on assumed premises, not a claim
    about any real lot, supplier, site, region or
    delivery. Assumed two-by-two population with both
    margins 50/50 but joint cells 40/10/10/40 percent
    and assumed cell defect rates 2/20/20/2 percent:
    the true rate is 5.6 percent. A quota that matches
    only the two margins can fill the cells 25/25/25/25
    -- both margins perfect -- and read 11 percent,
    about double; the extreme margin-perfect fills read
    2 percent (diagonal cells only) and 20 percent
    (off-diagonal only), so perfect margins are
    compatible with readings from 2 to 20 percent
    around a 5.6 percent truth. Interlocking the quota
    to the true joint cells repairs that term and no
    other: random selection inside the cells
    (stratified sampling, assumed n = 100 proportional)
    reads 5.6 percent with standard error about 2.184
    points, while the margin-only bias of 5.4 points is
    about 2.473 such standard errors; but convenience
    selection inside correct cells at an assumed half
    or quarter of each cell rate reads 2.8 or 1.4
    percent, and weighting or raking back to the
    margins changes nothing when the margins already
    match -- the 11 percent reading stays 11.
    Availability selection is the same mechanism in one
    number: with an assumed true rate of 10 percent,
    defective units assumed relatively available at
    ratio 0.1/0.25/0.5/ 2/4 against clean units read
    about 1.099/ 2.703/5.263/18.182/30.769 percent from
    the available pool. That bias does not shrink with
    sample size: at relative availability 0.2 assumed
    the reading is about 2.174 percent at assumed n =
    100, 400 or 10,000 alike, while the nominal
    binomial standard error at n = 400 is about 0.729
    points, so the 10 percent truth sits about 10.733
    nominal standard errors away and a nominal
    confidence interval excludes it with near certainty
    -- larger quota samples make the wrong number more
    precise. Filling a quota from the easy part of a
    cell is worse: assumed cell rate 10 percent
    concentrated in a hard 20 percent of the cell at 50
    percent, with the easy 80 percent clean, reads
    exactly 0 percent for any quota up to 80 percent of
    the cell, about 5.556 percent at a 90 percent fill
    and the true 10 only at a complete census of the
    cell. Substitution when a quota is hard to fill
    moves the reading toward the easy group: assumed
    groups 50/50 at 2 and 18 percent (true 10) read
    8/6/2 percent when an assumed 25/50/100 percent of
    the hard group's quota is substituted from the easy
    group. Units with zero inclusion chance bound what
    any quota can say: an assumed inaccessible 20
    percent at 30 percent defective with the accessible
    80 percent at 2.5 percent is a true 8 percent that
    reads 2.5, and knowing only the inaccessible share
    bounds the truth between 2 and 22 percent -- bound
    width equals the inaccessible share, 5/10/20/40
    points at assumed shares of 5/10/20/40 percent,
    whatever the sample size. Who fills the quota is a
    variance term no binomial formula carries: two
    assumed inspector types reading 2 and 18 percent
    (mean 10) give a between-inspector standard
    deviation of 8 points against a nominal 3-point
    binomial standard error at assumed n = 100, about
    7.111 times the variance, when one inspector fills
    the whole sample. Imperfect detection scales the
    reading down together: inspector sensitivity of an
    assumed 90/50 percent reads about 5.04/2.8 percent
    against the true 5.6. Effective quota control
    multiplies down: nominal 100 percent times assumed
    interlocked-joint share of 80 percent times assumed
    random-within-cell share of 70 percent times
    assumed acted-on share of 75 percent reads 42
    percent effective. No value states any real lot or
    supplier.

Reading: a quota sample's accuracy is set by the joint
cells it never declared and by who chooses inside each
cell, not by how perfectly its margins match; matching
margins is compatible with readings far on both sides
of the truth, the bias does not shrink as the sample
grows, and units with zero inclusion chance bound the
truth by their share alone. Consequences for the plan:
quota variables and joint interlocking against margins
only, within-cell selection and who chooses, relative
availability, easy-part filling, substitution, zero-
inclusion share and its bounds, filler discretion,
weighting back to the margins, bias that does not
shrink with n, nominal standard error against distance
from the truth, inspector sensitivity and effective
control, all declared.

Leitura: a precisão de uma amostra por cotas é fixada
pelas células conjuntas que ela nunca declarou e por
quem escolhe dentro de cada célula, não por quão
perfeitamente as margens batem; margens perfeitas são
compatíveis com leituras longe dos dois lados da
verdade, o viés não encolhe quando a amostra cresce, e
unidades com probabilidade de inclusão zero limitam a
verdade só pela sua parcela. Consequências para o
plano: variáveis de cota e interligação conjunta contra
só margens, seleção dentro da célula e quem escolhe,
disponibilidade relativa, preenchimento pela parte
fácil, substituição, parcela de inclusão zero e seus
limites, discricionariedade de quem preenche,
ponderação de volta às margens, viés que não encolhe
com n, erro-padrão nominal contra distância da verdade,
sensibilidade do inspetor e controle efetivo, tudo
declarado.

## PPS sampling: size is a prediction / Amostragem PPS: tamanho é uma previsão

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading or standard error / Leitura ou erro-padrão | True rate / Taxa verdadeira |
|---|---:|---:|
| Unweighted mean of cluster rates / Média não ponderada das taxas | 16.5% / 16,5% | 6% |
| PPS Hansen-Hurwitz, n = 20 / PPS Hansen-Hurwitz, n = 20 | SE about 1.565 pp / EP cerca de 1,565 p.p. | 6% |
| Equal-probability clusters, expansion / Conglomerados com probabilidades iguais, expansão | SE about 0.447 pp / EP cerca de 0,447 p.p. | 6% |
| Constant 6% rate, PPS / Taxa constante de 6%, PPS | SE exactly 0 / EP exatamente 0 | 6% |
| Constant 6% rate, equal probability / Taxa constante de 6%, probabilidades iguais | SE about 2.012 pp / EP cerca de 2,012 p.p. | 6% |
| Fixed fraction 10% second stage, unweighted / Segundo estágio com fração fixa de 10%, não ponderado | about 2.769% / cerca de 2,769% | 6% |
| Stale size (large recorded 200), unweighted / Tamanho desatualizado (grande registrado 200), não ponderado | about 8.333% / cerca de 8,333% | 6% |
| Zero-recorded size, 10% of units / Tamanho zero registrado, 10% das unidades | 3% (bound 2.7-12.7% / limite 2,7-12,7%) | 5.7% / 5,7% |

    PPS sampling: size is a prediction.

        Exact arithmetic on assumed premises, not a
        claim about any real lot, supplier, site,
        region or delivery. Assumed 100 clusters:
        80 small of assumed size 25 units at an
        assumed 20 percent defect rate (5 defective
        each) and 20 large of assumed size 400 at
        an assumed 2.5 percent rate (10 defective
        each): 10,000 units, 600 defective, true
        rate 6 percent, while the unweighted mean
        of cluster rates reads 16.5 percent.
        Probability-proportional-to-size selection
        with replacement, assumed n = 20 draws,
        gives each small cluster an assumed 0.25
        percent draw probability and each large
        one 4 percent (group shares 20/80), and
        the Hansen-Hurwitz estimator is unbiased,
        but its standard error is about 1.565
        points against about 0.447 points for
        equal-probability cluster selection with
        expansion weighting -- about 3.5 times
        worse -- because defect count barely
        follows size here (5 against 10 while size
        differs 16-fold). Reverse the premise and
        the verdict reverses: at an assumed
        constant 6 percent rate in every cluster,
        defective count proportional to size, PPS
        Hansen-Hurwitz variance is exactly zero
        while equal-probability selection reads a
        standard error of about 2.012 points. PPS
        is a bet that size predicts the total, and
        the bet is declared, not assumed. The
        self-weighting second stage is equally
        conditional: an assumed fixed take of 10
        units per selected cluster makes every
        unit's inclusion probability exactly 2
        percent, but an assumed fixed fraction of
        10 percent per cluster instead gives units
        in small clusters about 0.5 percent and in
        large ones about 8 percent inclusion -- a
        16-fold ratio -- and the unweighted unit
        sample reads about 2.769 percent against
        the 6 percent truth. A stale size measure
        rewrites the design silently: large
        clusters recorded at an assumed 200 instead
        of 400 move the group draw share to about
        66.7 percent and an unweighted mean of
        cluster rates reads about 8.333 percent,
        while correct weighting by the actual
        selection probabilities stays unbiased
        with standard error about 0.949 points --
        here the error helps, because it moves
        selection toward equal probability where
        size mispredicts. A minimum recorded size
        does the opposite damage: flooring small
        clusters at an assumed recorded 100 makes
        the group draw shares 50/50 and the
        unweighted reading 11.25 percent. With
        replacement, duplicates spend the sample:
        assumed 20 PPS draws visit only about
        15.066 distinct clusters in expectation
        (about 3.906 small and 11.160 large)
        against about 18.209 under equal
        probability; a given small cluster is
        never drawn about 95.117 percent of the
        time, a given large one about 44.200
        percent, and about 1.153 percent of
        samples contain no small cluster at all.
        A cluster holding an assumed 40 percent of
        all units breaks the without-replacement
        formula outright: n times its share is 8,
        above any inclusion probability, it is hit
        an expected 8 times in 20 with-replacement
        draws, and it must be taken as a certainty
        stratum with the rest sampled separately.
        Clusters recorded with size zero are never
        selected at all: an assumed 10 percent of
        units in zero-recorded clusters at 30
        percent defective with the rest reading
        3 percent is a true 5.7 percent, and
        knowing only the zero-recorded share
        bounds the truth between 2.7 and 12.7
        percent, width equal to the share.
        Unequal weights shrink the sample that
        counts: at the expected composition the
        Hansen-Hurwitz weights (20 for small,
        1.25 for large) give a Kish design effect
        of 3.25, an effective sample of about
        6.154 of the assumed 20 draws. Imperfect
        detection scales the reading down together:
        inspector sensitivity of an assumed 90/50
        percent reads 5.4/3.0 percent against the
        true 6. Effective PPS control multiplies
        down: nominal 100 percent times assumed
        current-size-measure share of 80 percent
        times assumed correct-weighting share of
        70 percent times assumed acted-on share of
        75 percent reads 42 percent effective. No
        value states any real lot or supplier.


Reading: PPS accuracy is set by whether the size measure
predicts the defective total, not by how faithfully
selection follows size; the same design is exact when
count follows size and about 3.5 times worse than equal
probability when it does not, self-weighting holds only
for a fixed take with a current size measure, duplicates
and certainty units spend or break the draw count, and
zero-recorded size bounds the truth by its share alone.
Consequences for the plan: size measure and its age,
evidence that size predicts the total, replacement and
duplicate handling, certainty units, second-stage take
against fraction, zero-size units and their bounds,
weighting by actual probabilities, weight variation and
effective sample size, standard error under both
premises, stale-measure behaviour, inspector sensitivity
and effective control, all declared.

Leitura: a precisão PPS é fixada por a medida de tamanho
prever ou não o total de defeitos, não por quão fielmente
a seleção acompanha o tamanho; o mesmo desenho é exato
quando a contagem acompanha o tamanho e cerca de 3,5
vezes pior que probabilidades iguais quando não
acompanha, a autoponderação só vale com retirada fixa e
medida atualizada, duplicatas e unidades de certeza
gastam ou quebram a contagem de sorteios, e tamanho zero
registrado limita a verdade só pela sua parcela.
Consequências para o plano: medida de tamanho e sua
idade, evidência de que o tamanho prevê o total,
reposição e tratamento de duplicatas, unidades de
certeza, retirada contra fração no segundo estágio,
unidades com tamanho zero e seus limites, ponderação
pelas probabilidades reais, variação de pesos e tamanho
efetivo da amostra, erro-padrão sob as duas premissas,
comportamento com medida desatualizada, sensibilidade do
inspetor e controle efetivo, tudo declarado.

## Two-phase sampling: the screen is a stratifier / Amostragem em duas fases: a triagem é um estratificador

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading or standard error / Leitura ou erro-padrão | True rate / Taxa verdadeira |
|---|---:|---:|
| Proxy-positive share (sens. 80%, spec. 90%) / Parcela positiva no proxy (sens. 80%, espec. 90%) | 13.5% / 13,5% | 5% |
| Defect rate, proxy-positive stratum / Taxa de defeito, estrato positivo no proxy | about 29.630% / cerca de 29,630% | 5% |
| Defect rate, proxy-negative stratum / Taxa de defeito, estrato negativo no proxy | about 1.156% / cerca de 1,156% | 5% |
| Two-phase, optimal 40/60 allocation / Duas fases, alocação ótima 40/60 | SE about 0.786 pp / EP cerca de 0,786 p.p. | 5% |
| Gold-standard only, same budget / Só padrão-ouro, mesmo orçamento | SE about 0.890 pp / EP cerca de 0,890 p.p. | 5% |
| Useless proxy (50/50), same budget / Proxy inútil (50/50), mesmo orçamento | SE about 1.090 pp / EP cerca de 1,090 p.p. | 5% |
| Verify positives only / Verificar só positivos | 4% / 4% | 5% |
| Pooled verified, unweighted / Verificados juntos, sem ponderar | about 12.545% / cerca de 12,545% | 5% |
| Differential phase-two nonresponse / Não resposta diferencial na segunda fase | about 3.118% / cerca de 3,118% | 5% |
| Drifted screen, old calibration / Triagem derivada, calibração velha | about 4.573% / cerca de 4,573% | 5% |

    Two-phase sampling: the screen is a stratifier.

        Exact arithmetic on assumed premises, not a
        claim about any real lot, supplier, site,
        region or delivery. Assumed true defect rate
        5 percent and an assumed cheap proxy screen
        with assumed sensitivity 80 percent and
        specificity 90 percent: the proxy-positive
        share is 13.5 percent, of which about 29.630
        percent are truly defective, while the
        proxy-negative stratum still carries about
        1.156 percent defective -- the screen sorts,
        it does not diagnose. Assumed budget 12,000
        cost units, proxy cost 1 and gold-standard
        verification cost 20 assumed: gold-standard
        only buys 600 verifications and a standard
        error of about 0.890 points. Two-phase --
        assumed 4,000 screened, then 400 verified
        with optimal allocation about 40/60 across
        proxy-positive and proxy-negative strata --
        reads a standard error of about 0.786 points
        including phase-one weight estimation,
        because the cheap screen concentrates
        verification where defects are. The gain is
        a bet on the screen: an assumed useless
        proxy (sensitivity and specificity 50
        percent) leaves both strata at 5 percent and
        the same budget reads about 1.090 points,
        worse than gold-standard only, the screening
        third of the budget spent for nothing.
        Allocation is the second bet: equal
        allocation across strata reads about 0.786
        points in phase two alone and proportional
        allocation about 0.975, against about 0.771
        optimal, because the small positive stratum
        carries most of the variance. Verifying only
        proxy-positives, the common shortcut, assumes
        the negative stratum clean and reads exactly
        4 percent against the 5 percent truth at
        assumed sensitivity 80, and 2.5 percent at
        assumed sensitivity 50 -- every missed defect
        is a silent subtraction. Pooling the verified
        sample unweighted is the mirror error: at
        40/60 allocation it reads about 12.545
        percent, because verification deliberately
        oversamples the positive stratum and only
        phase-one weights undo that. Differential
        phase-two nonresponse reopens the bias:
        defective units assumed to respond at 50
        percent against 90 for clean units read
        about 3.118 percent weighted, with no
        warning in the response count alone. A
        drifting screen breaks old calibration:
        sensitivity assumed to fall to 50 percent
        moves the positive share to 12 percent and
        applying the old stratum rates reads about
        4.573 percent, while re-estimating both
        strata in phase two stays unbiased -- the
        calibration is perishable, the design is
        not. Cost ratio moves the verdict only at
        the margins here: at assumed gold cost 5 the
        two-phase standard error is about 0.415
        points against about 0.445 gold-only, and at
        assumed gold cost 100 about 1.730 against
        about 1.990. Imperfect verification scales
        the reading down together: gold-standard
        sensitivity of an assumed 90/50 percent
        reads 4.5/2.5 percent against the true 5.
        Effective two-phase control multiplies down:
        nominal 100 percent times assumed
        both-strata-verified share of 80 percent
        times assumed correctly-weighted share of
        70 percent times assumed acted-on share of
        75 percent reads 42 percent effective. No
        value states any real lot or supplier.


Reading: two-phase accuracy is bought by the screen
sorting defects into a small rich stratum, not by the
screen being right about any unit; the same budget is
worse than gold-standard only when the screen carries
no information, verifying only positives subtracts
every missed defect, pooling the verified sample
inverts the oversampling into a false alarm, and
differential nonresponse or a drifted screen with old
calibration reopens bias that sample size cannot close.
Consequences for the plan: screen sensitivity and
specificity, phase sizes and costs, verification
fractions and allocation in each stratum, whether
negatives are verified, weighting by phase-one shares,
nonresponse by true status, drift and recalibration,
cost ratio, standard error against gold-only under
informative and useless screens, shortcut readings,
inspector sensitivity and effective control, all
declared.

Leitura: a precisão em duas fases é comprada pela
triagem separando defeitos num estrato pequeno e rico,
não pela triagem acertar qualquer unidade; o mesmo
orçamento é pior que só padrão-ouro quando a triagem
não carrega informação, verificar só positivos subtrai
todo defeito perdido, juntar a amostra verificada
inverte a sobreamostragem num alarme falso, e não
resposta diferencial ou triagem derivada com calibração
velha reabre viés que tamanho de amostra não fecha.
Consequências para o plano: sensibilidade e
especificidade da triagem, tamanhos e custos das fases,
frações de verificação e alocação em cada estrato, se
os negativos são verificados, ponderação pelas parcelas
da primeira fase, não resposta por estado verdadeiro,
deriva e recalibração, razão de custo, erro-padrão
contra só padrão-ouro sob triagem informativa e inútil,
leituras de atalho, sensibilidade do inspetor e
controle efetivo, tudo declarado.

## Capture-recapture: the overlap is the assumption / Captura-recaptura: a sobreposição é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Estimate / Estimativa | True total / Total verdadeiro |
|---|---:|---:|
| Independent lists 40%/30%, overlap 120 / Listas independentes 40%/30%, sobreposição 120 | 1,000 (Chapman about 996.529) / 1.000 (Chapman cerca de 996,529) | 1,000 / 1.000 |
| Union seen / União vista | 580 seen, 420 unseen / 580 vistos, 420 não vistos | 1,000 / 1,000 |
| Dependence odds ratio 2 / Dependência, razão de chances 2 | about 772.311 / cerca de 772,311 | 1,000 / 1.000 |
| Dependence odds ratio 0.5 / Dependência, razão de chances 0,5 | about 1,386.546 / cerca de 1.386,546 | 1,000 / 1.000 |
| Heterogeneity, pooled / Heterogeneidade, junto | 640 / 640 | 1,000 / 1,000 |
| Heterogeneity, per stratum / Heterogeneidade, por estrato | 500 + 500 / 500 + 500 | 1,000 / 1.000 |
| False matches +25% / Pareamentos falsos +25% | 800 / 800 | 1,000 / 1.000 |
| Missed matches 25% / Pareamentos perdidos 25% | about 1,333.333 / cerca de 1.333,333 | 1,000 / 1.000 |
| Turnover 10% between lists / Rotatividade de 10% entre listas | about 1,111.111 / cerca de 1.111,111 | 1,000 / 1.000 |
| Trap-shy recapture 15% / Recaptura evitada, 15% | 1,600 / 1.600 | 1,000 / 1.000 |

    Capture-recapture (dual-system) estimation:
    the overlap is the assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed true total 1,000
    defective or missing units and two assumed
    independent lists capturing 40 and 30 percent:
    the lists hold 400 and 300, the overlap is
    120, the union seen is 580 and 420 are seen
    by neither -- two lists that together see
    most of the total still leave over two fifths
    unseen. Lincoln-Petersen (400 x 300 / 120)
    reads exactly 1,000 and Chapman about 996.529
    with standard error about 58.359, about 5.836
    percent, so even the textbook case carries
    roughly plus or minus 11 percent at two
    standard errors. Small overlap breaks it:
    assumed capture 5 percent in each list gives
    lists of 50 and expected overlap 2.5, the
    chance of zero overlap is about 7.198 percent
    and of at most two about 53.750 percent;
    overlap 0 makes Lincoln-Petersen infinite
    (Chapman 2,600), overlap 1 reads 2,500 and
    overlap 3 reads about 833.333 -- one matched
    pair moves the estimate by hundreds. Positive
    dependence is the silent failure: at assumed
    odds ratio 2 between lists the overlap rises
    to about 155.378 and the estimate falls to
    about 772.311, about 22.769 percent low, and
    at odds ratio 4 to about 632.768; negative
    dependence at odds ratio 0.5 inflates it to
    about 1,386.546 and at 0.25 to about
    2,073.610. Two lists alone cannot estimate
    that dependence: without an independence
    argument the data bound the total only below,
    at the 580 seen, with no upper bound.
    Heterogeneity acts like positive dependence
    even when lists are independent within each
    group: assumed half easy units captured at
    70 percent in each list and half hard at 10
    percent keep the same 400 and 300 list sizes
    but overlap 250, reading 640, about 36
    percent low; estimating per stratum recovers
    500 plus 500, but the hard stratum alone
    carries standard error about 144.571 against
    about 9.533 for the easy one, so the repair
    is paid for in variance where capture is
    rare. Matching errors divide straight
    through: inflating the overlap by assumed
    10/25/50 percent false matches reads about
    909.091/800/666.667, missing assumed
    10/25/50 percent of true matches reads about
    1,111.111/1,333.333/2,000, and assumed 10
    percent false positives in each list read
    1,210. The population must stay closed:
    assumed 10 percent turnover between lists
    reads about 1,111.111, and capture changing
    behaviour -- marked units recaptured at
    assumed 45 percent against 30 unmarked --
    reads 800, while marked units avoiding
    recapture at assumed 15 percent read 1,600.
    Equal sensitivity loss in both lists does not
    bias the ratio under independence (assumed
    90/50 percent sensitivity still reads 1,000)
    but the union seen falls from 580 to about
    532.8/320, so a correct total can hide a
    shrinking seen set. Effective capture-
    recapture control multiplies down: nominal
    100 percent times assumed independence-
    defended share of 80 percent times assumed
    matching-audited share of 70 percent times
    assumed acted-on share of 75 percent reads
    42 percent effective. No value states any
    real lot or supplier.

Reading: two lists estimate the unseen only through
the overlap, and the overlap is exactly where
dependence, heterogeneity, matching error, turnover
and behaviour change all hide; positive dependence
and heterogeneity shrink the estimate silently, small
overlap makes one matched pair worth hundreds, and
without an independence argument the honest statement
is a lower bound at the union seen, not a total.
Consequences for the plan: the two lists and the
independence argument, capture shares and overlap,
matching rule with false-match and missed-match rates,
false positives, closure, behaviour change,
heterogeneity and stratification, lower bound,
estimator and standard error, small-overlap behaviour,
dependence sensitivity, inspector sensitivity and
effective control, all declared.

Leitura: duas listas estimam o não visto só pela
sobreposição, e a sobreposição é exatamente onde
dependência, heterogeneidade, erro de pareamento,
rotatividade e mudança de comportamento se escondem;
dependência positiva e heterogeneidade encolhem a
estimativa em silêncio, sobreposição pequena faz um
par pareado valer centenas, e sem argumento de
independência a afirmação honesta é um limite inferior
na união vista, não um total. Consequências para o
plano: as duas listas e o argumento de independência,
parcelas de captura e sobreposição, regra de
pareamento com taxas de pareamento falso e perdido,
falsos positivos, fechamento, mudança de
comportamento, heterogeneidade e estratificação,
limite inferior, estimador e erro-padrão,
comportamento com sobreposição pequena, sensibilidade
à dependência, sensibilidade do inspetor e controle
efetivo, tudo declarado.

## Snowball / respondent-driven sampling: the network is the assumption / Bola de neve / orientada por respondentes: a rede é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True share A / Parcela verdadeira de A |
|---|---:|---:|
| Naive referral pool, degree 10 vs 5 / Reservatório ingênuo, grau 10 contra 5 | about 33.333% / cerca de 33,333% | 20% / 20% |
| Inverse-degree weighted / Ponderado pelo inverso do grau | 20% / 20% | 20% / 20% |
| Equilibrium (RDS-I) / Equilíbrio (RDS-I) | 20% / 20% | 20% / 20% |
| A underreports degree by half / A subrelata o grau pela metade | about 33.333% / cerca de 33,333% | 20% / 20% |
| All-A seeds, wave 10 / Sementes todas de A, onda 10 | about 35.217% / cerca de 35,217% | 20% / 20% |
| Bottleneck 2% cross, wave 10 / Gargalo de 2% cruzado, onda 10 | about 83.242% / cerca de 83,242% | 20% / 20% |
| Differential redemption 80%/40% / Resgate diferencial 80%/40% | about 62.069% / cerca de 62,069% | 20% / 20% |
| Duplicates +10%, all A / Duplicatas +10%, todas de A | about 35.484% / cerca de 35,484% | 20% / 20% |
| Design effect, autocorrelation 0.7 / Efeito de desenho, autocorrelação 0,7 | about 5.667 (effective n about 70.588 of 400) / cerca de 5,667 (n efetivo de cerca de 70,588 de 400) | 20% / 20% |

    Snowball / respondent-driven sampling: the
    network is the assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed true share of
    group A (say, sites with a hidden defect)
    20 percent, assumed mean network degree 10
    in A against 5 in B, and assumed recruitment
    A-to-A 80 percent and B-to-A 10 percent
    (homophily indices about 0.750 and 0.500):
    the referral pool and the long-run chain
    composition both sit at about 33.333 percent
    A, not 20, because better-connected A
    members are recruited at twice the rate --
    the naive sample share overstates A by about
    13.333 points with no one lying.
    Inverse-degree weighting and the equilibrium
    (RDS-I) estimator both recover exactly 20
    percent under these premises, but they spend
    the degree reports: if A underreports degree
    by half (5 instead of 10) the weighted
    reading is about 33.333 percent, the naive
    bias back in full, and if A overreports
    twofold (20) it reads about 11.111 percent.
    Seeds are not forgotten quickly: from assumed
    all-A seeds the A share by wave is
    100/80/66/56.2/44.538 percent at waves
    0/1/2/3/5 and still about 35.217 percent at
    wave 10, converging to 33.333 percent by a
    factor 0.7 per wave; under an assumed
    bottleneck (cross-recruitment 2 percent
    each way) all-A seeds still read about
    83.242 percent at wave 10 and about 72.1
    percent at wave 20 against a 50 percent
    stationary share, so a short chain reports
    its seeds and its bottleneck, not the
    population. The chain must also survive:
    assumed 3 coupons with 50 percent redemption
    branch at 1.5 per participant and 5 seeds
    reach about 374.434 expected participants by
    wave 8, but assumed 30 percent redemption
    branches at 0.9, below the one-third
    survival threshold, and the whole forest
    expects only 50 participants ever -- a dying
    chain is a convenience sample with extra
    steps. Differential redemption reopens bias
    inside the estimator premises: coupons
    landing in A assumed redeemed at 80 percent
    against 40 percent in B move the stationary
    composition to about 62.069 percent A.
    Duplicates do the same quietly: assumed 10
    percent extra duplicate participations, all
    from A, move a 33.333 percent reading to
    about 35.484 percent. Precision is not the
    nominal n: under an assumed chain
    autocorrelation of 0.7 the design effect is
    about 5.667, so 400 participants carry the
    information of about 70.588 independent draws
    and the standard error at 20 percent is
    about 4.761 points against 2 points naive.
    Imperfect classification scales the reading
    down together: inspector sensitivity of an
    assumed 90/50 percent reads 18/10 percent
    against the true 20 percent after weighting.
    Effective snowball control multiplies down:
    nominal 100 percent times assumed
    seed-and-wave-documented share of 80 percent
    times assumed degree-validated share of 70
    percent times assumed acted-on share of 75
    percent reads 42 percent effective. No value
    states any real lot or supplier.

Reading: a referral chain samples the network, not
the population: better-connected groups are recruited
at higher rates, so the naive share is biased before
anyone answers; weighting repairs it only by spending
degree reports that can be wrong by the same factor,
seeds and bottlenecks persist for many waves, a chain
below the redemption threshold dies into convenience,
and differential redemption, duplicates and chain
autocorrelation each reopen bias or inflate variance
silently. Consequences for the plan: seeds, coupons
and redemption by group, waves and stabilisation,
degree measurement and validation, homophily,
bottlenecks, duplicate controls, differential
redemption, estimator choice, design effect, naive
against weighted readings, seed dependence by wave,
inspector sensitivity and effective control, all
declared.

Leitura: uma cadeia de indicações amostra a rede, não
a população: grupos mais conectados são recrutados a
taxas maiores, de modo que a parcela ingênua é viesada
antes de alguém responder; a ponderação repara só
gastando relatos de grau que podem errar pelo mesmo
fator, sementes e gargalos persistem por muitas
ondas, uma cadeia abaixo do limiar de resgate morre
em conveniência, e resgate diferencial, duplicatas e
autocorrelação da cadeia reabrem viés ou inflam a
variância em silêncio. Consequências para o plano:
sementes, cupons e resgate por grupo, ondas e
estabilização, medição e validação do grau,
homofilia, gargalos, controles de duplicatas, resgate
diferencial, escolha do estimador, efeito de desenho,
leituras ingênua contra ponderada, dependência das
sementes por onda, sensibilidade do inspetor e
controle efetivo, tudo declarado.

## Adaptive cluster sampling: the cluster is the assumption / Amostragem adaptativa em conglomerados: o conglomerado é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True defective / Defeituosas verdadeiras |
|---|---:|---:|
| Naive final-sample mean, 5 networks of 10 / Média ingênua da amostra final, 5 redes de 10 | about 255.799 total / cerca de 255,799 no total | 50 / 50 |
| Horvitz-Thompson over networks / Horvitz-Thompson sobre redes | standard error about 16.101 / erro-padrão de cerca de 16,101 | 50 / 50 |
| Simple random sampling of 100 / Amostragem aleatória simples de 100 | standard error about 20.686 / erro-padrão de cerca de 20,686 | 50 / 50 |
| Expected final sample with edge units / Amostra final esperada com unidades de borda | about 173.369 units / cerca de 173,369 unidades | 50 / 50 |
| 10 networks of 5 / 10 redes de 5 | standard error about 18.614 / erro-padrão de cerca de 18,614 | 50 / 50 |
| 1 network of 50 / 1 rede de 50 | standard error about 3.353, miss about 0.448% reads 0 / erro-padrão de cerca de 3,353, perda de cerca de 0,448% lê 0 | 50 / 50 |
| All 5 networks trigger / Todas as 5 redes disparam | probability about 11.501% / probabilidade de cerca de 11,501% | 50 / 50 |

    Adaptive cluster sampling: the cluster is
    the assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed population of
    1,000 units with 50 defective (5 percent)
    grouped in 5 networks of 10 defective units
    each, the other 950 units clean singletons,
    and an assumed initial simple random sample
    of 100 units that expands to the whole
    network whenever it touches a defective
    unit. A network of 10 is touched with
    probability about 65.307 percent, so about
    3.265 networks are expected to trigger,
    about 32.654 defective units are expected
    to be observed, and the expected final
    sample is about 127.654 units before edge
    units. The naive mean of that final sample
    reads about 25.580 percent defective, a
    total of about 255.799 against the true
    50 -- expansion deliberately oversamples
    defect, so the final sample cannot be read
    as if it were random. The Horvitz-Thompson
    estimator over triggered networks (network
    total divided by its touch probability) is
    unbiased here with standard error about
    16.101 against about 20.686 for plain
    simple random sampling of 100, a variance
    cut of about 39.4 percent bought with about
    27.654 percent more expected units; but
    assumed edge units of 14 per triggered
    network add about 45.715 expected units,
    taking the expected final sample to about
    173.369, and variance times expected cost
    then reads about 44,946 against about
    42,793 for simple random sampling -- the
    perimeter can eat the whole gain. The
    modified Hansen-Hurwitz estimator gains
    nothing in this extreme: with homogeneous
    networks its transformed value equals the
    unit value, so its variance equals simple
    random sampling while the field cost is
    higher. Everything rides on how clustered
    the defect really is: the same 50 defective
    as 10 networks of 5 (touch probability
    about 41.017 percent) give standard error
    about 18.614 at expected final sample about
    115.508; as one network of 50 (touch
    probability about 99.552 percent) standard
    error falls to about 3.353 and a hit reads
    about 50.225, but the assumed 0.448 percent
    miss reads 0; as 50 isolated singletons
    adaptive sampling is simple random sampling
    with extra paperwork. If defect is in fact
    dispersed, assumed expansion to 4 neighbours
    per defective unit found adds about 20
    units to find about 0.981 extra defective
    units. Neighbourhood definition is a design
    choice with teeth: counting diagonals merges
    two networks into one of 20, whose touch
    probability is about 88.100 percent, raising
    both precision and expected cost. False
    triggers tax the budget: assumed 2 percent
    of clean units falsely triggering expansion
    to 4 neighbours adds about 7.6 expected
    units for no information. A budget cap that
    truncates expansion so only 30 of the 50
    defective units are observed reads 40
    percent low if the estimator is not adjusted
    for the truncation, and all 5 networks
    trigger together with probability about
    11.501 percent, so the expensive tail is
    not rare. Imperfect classification scales
    the reading down together: inspector
    sensitivity of an assumed 90/50 percent
    recognises 45/25 of the 50 defective units.
    Effective adaptive control multiplies down:
    nominal 100 percent times assumed
    cluster-evidence share of 80 percent times
    assumed neighbourhood-and-edge-documented
    share of 70 percent times assumed acted-on
    share of 75 percent reads 42 percent
    effective. No value states any real lot or
    supplier.

Reading: adaptive expansion deliberately oversamples
defect, so the final sample is a biased mirror -- its
naive mean reads about five times the true total here
-- and only a design-based estimator over networks
repairs it, at an expected cost set by network size,
neighbourhood definition and edge units that can eat
the whole variance gain. The gain itself is rented
from clustering: dispersed defect turns expansion into
paid wandering, homogeneous networks leave the
modified Hansen-Hurwitz estimator with simple-random
variance at higher cost, and budget truncation, false
triggers and inspector sensitivity each reopen bias or
cost silently. Consequences for the plan: clustering
evidence and network size, initial sample, trigger
condition and threshold, neighbourhood definition,
edge-unit rule and cost, estimator choice, budget cap
and truncation handling, false triggers, expected
final sample against simple random sampling, naive
against design-based readings, inspector sensitivity
and effective control, all declared.

Leitura: a expansão adaptativa superamostra o defeito
de propósito, de modo que a amostra final é um espelho
viesado — sua média ingênua lê cerca de cinco vezes o
total verdadeiro aqui — e só um estimador baseado no
desenho sobre redes a repara, a um custo esperado
definido por tamanho de rede, definição de vizinhança
e unidades de borda que podem comer todo o ganho de
variância. O ganho em si é alugado do agrupamento:
defeito disperso transforma a expansão em passeio pago,
redes homogêneas deixam o estimador de Hansen-Hurwitz
modificado com variância de amostragem aleatória
simples a custo maior, e truncamento de orçamento,
disparos falsos e sensibilidade do inspetor reabrem
viés ou custo em silêncio. Consequências para o plano:
evidência de agrupamento e tamanho de rede, amostra
inicial, condição e limiar de disparo, definição de
vizinhança, regra e custo das unidades de borda,
escolha do estimador, teto de orçamento e tratamento
do truncamento, disparos falsos, amostra final
esperada contra amostragem aleatória simples, leituras
ingênua contra baseadas no desenho, sensibilidade do
inspetor e controle efetivo, tudo declarado.

## Ranked set sampling: the ranking is the assumption / Amostragem por conjuntos ordenados: a ordenação é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True mean / Média verdadeira |
|---|---:|---:|
| Balanced ranked set m = 3, r = 10, 30 measured / Conjuntos ordenados balanceados m = 3, r = 10, 30 medidas | standard error about 0.037268 / erro-padrão de cerca de 0,037268 | 0.5 / 0,5 |
| Simple random sampling of 30 / Amostragem aleatória simples de 30 | standard error about 0.052705 / erro-padrão de cerca de 0,052705 | 0.5 / 0,5 |
| Ranked set m = 5, 150 screened / Conjuntos ordenados m = 5, 150 triadas | standard error about 0.030429 / erro-padrão de cerca de 0,030429 | 0.5 / 0,5 |
| Imperfect ranking rho = 0.5 / Ordenação imperfeita rho = 0,5 | standard error about 0.049301 / erro-padrão de cerca de 0,049301 | 0.5 / 0,5 |
| Screening cost s = 0.5, same budget / Custo de triagem s = 0,5, mesmo orçamento | simple random standard error about 0.033333 beats ranked set / erro-padrão aleatório simples de cerca de 0,033333 vence conjuntos ordenados | 0.5 / 0,5 |
| Only rank 1 measured / Só o posto 1 medido | reads 0.25 / lê 0,25 | 0.5 / 0,5 |
| Extremes-only, assumed exponential / Só extremos, exponencial assumido | reads about 1.083 / lê cerca de 1,083 | 1 / 1 |

    Ranked set sampling: the ranking is
    the assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed quality score
    uniform on [0, 1] (mean 0.5, variance
    1/12, about 0.083333), assumed set size
    m = 3 and assumed r = 10 cycles: 90 units
    are screened by judgment ranking inside
    each set of 3, but only 30 are measured,
    one per rank per cycle. The rank means are
    0.25, 0.5 and 0.75, and the balanced
    ranked-set mean has standard error about
    0.037268 against about 0.052705 for simple
    random sampling of the same 30 measured
    units -- variance halved, relative precision
    2, bought entirely with ranking. Bigger sets
    buy more on paper: m = 2 (60 screened)
    standard error about 0.043033, relative
    precision 1.5; m = 5 (150 screened) about
    0.030429, relative precision 3; m = 10
    (300 screened) about 0.022473, relative
    precision 5.5 -- but the screening burden
    grows with m squared per cycle, and ranking
    10 units by eye is a different promise from
    ranking 3. Imperfect ranking rents the gain
    back: under an assumed concomitant model
    where the judgment rank means shrink toward
    the overall mean by an assumed ranking
    correlation rho, the variance factor against
    simple random sampling is 1 - 0.5 rho
    squared here, so rho = 0.9/0.8/0.5 reads
    variance factor about 0.595/0.680/0.875 and
    standard error about 0.040654/0.043461/
    0.049301, and rho = 0 is simple random
    sampling with extra paperwork; balanced
    ranked set sampling stays unbiased at any
    rho, so bad ranking wastes effort before it
    lies. Screening is not free: if screening
    one unit costs an assumed s of measuring
    one, the m = 3 design costs 30 + 90 s, and
    simple random sampling on the same budget
    reads standard error about 0.046225 at
    s = 0.1 (ranked set still wins), breaks
    even at s = 1/3, and wins outright at
    s = 0.5 (budget 75, standard error about
    0.033333 against 0.037268); break-even
    screening cost is s = 0.25 for m = 2 and
    s = 0.4 for m = 5. Which ranks get measured
    is a design choice with teeth: measuring
    only rank 1 reads 0.25, 50 percent low, and
    only rank 3 reads 0.75; median-only ranked
    set sampling (30 sets of 3, only the median
    measured) reads standard error about
    0.040825, worse than balanced; extremes-only
    (alternating ranks 1 and 3) reads about
    0.035355 here, better than balanced, but
    only because the assumed distribution is
    symmetric -- under an assumed exponential
    score the extremes average about 1.083
    against a true mean of 1, an 8.333 percent
    bias. Distribution shape sets the ceiling:
    perfect-ranking variance factor about 0.5
    for the assumed uniform, about 0.523 for an
    assumed normal score, about 0.611 for an
    assumed exponential score. Ties dissolve
    ranking: with an assumed three-level score
    in equal thirds, about 11.111 percent of
    sets of 3 are all tied and the judgment rank
    inside them is arbitrary. A target standard
    error of an assumed 0.02 needs about 34.722
    cycles (35 whole cycles, 105 measured, 315
    screened) against about 208.333 simple
    random units (209 whole). Imperfect
    classification scales the reading down
    together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective ranked-set control multiplies
    down: nominal 100 percent times assumed
    ranking-evidence share of 80 percent times
    assumed set-formation-and-ranking-protocol
    documented share of 70 percent times
    assumed acted-on share of 75 percent reads
    42 percent effective. No value states any
    real lot or supplier.


Reading: ranked set sampling buys precision with
judgment instead of measurement -- variance halved here
at the same 30 measured units -- but the gain is rented
from ranking quality, set size and cheap screening:
imperfect ranking shrinks it toward simple random
sampling, screening cost past an assumed third of
measurement cost makes plain random sampling on the
same budget better, bigger sets multiply the screening
burden with m squared, and unbalanced rank choices
reopen bias the balanced design never had. Consequences
for the plan: ranking evidence and correlation, set size
and cycles, set formation, ranker and proxy, tie
handling, ranks measured, screening against measurement
cost, measured against screened units, imperfect-ranking
and same-budget readings, inspector sensitivity and
effective control, all declared.

Leitura: a amostragem por conjuntos ordenados compra
precisão com julgamento em vez de medição — variância
pela metade aqui com as mesmas 30 unidades medidas — mas
o ganho é alugado da qualidade da ordenação, do tamanho
do conjunto e da triagem barata: ordenação imperfeita o
encolhe rumo à amostragem aleatória simples, custo de
triagem acima de um terço assumido do custo de medição
torna a amostragem aleatória simples com o mesmo
orçamento melhor, conjuntos maiores multiplicam o ônus
da triagem com m ao quadrado e escolhas de postos
desbalanceadas reabrem viés que o desenho balanceado
nunca teve. Consequências para o plano: evidência e
correlação da ordenação, tamanho do conjunto e ciclos,
formação dos conjuntos, quem ordena e o proxy,
tratamento de empates, postos medidos, custo de triagem
contra medição, unidades medidas contra triadas,
leituras com ordenação imperfeita e com o mesmo
orçamento, sensibilidade do inspetor e controle efetivo,
tudo declarado.

## Latin hypercube sampling: the margin is the assumption / Amostragem por hipercubo latino: a margem é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True mean / Média verdadeira |
|---|---:|---:|
| Latin hypercube N = 10, additive f(x) = x / Hipercubo latino N = 10, aditiva f(x) = x | standard error about 0.009129 / erro-padrão de cerca de 0,009129 | 0.5 / 0,5 |
| Simple random sampling of 10 / Amostragem aleatória simples de 10 | standard error about 0.091287 / erro-padrão de cerca de 0,091287 | 0.5 / 0,5 |
| Latin hypercube N = 50, additive / Hipercubo latino N = 50, aditiva | standard error about 0.000816 / erro-padrão de cerca de 0,000816 | 0.5 / 0,5 |
| Non-monotone f = (x - 0.5) squared / Não monotônica f = (x - 0,5) ao quadrado | standard error about 0.005249, variance factor about 0.0496 / erro-padrão de cerca de 0,005249, fator de variância de cerca de 0,0496 | 0.083333 / 0,083333 |
| Pure interaction f = (x - 0.5)(y - 0.5) / Interação pura f = (x - 0,5)(y - 0,5) | standard error about 0.027750, worse than simple random about 0.026352 / erro-padrão de cerca de 0,027750, pior que aleatória simples de cerca de 0,026352 | 0 / 0 |
| Sorted pairing, interaction / Emparelhamento ordenado, interação | reads about 0.083333 / lê cerca de 0,083333 | 0 / 0 |
| Replicated 5 x 10 against one N = 50 / Replicado 5 x 10 contra um N = 50 | standard error about 0.004082 against about 0.000816 / erro-padrão de cerca de 0,004082 contra cerca de 0,000816 | 0.5 / 0,5 |

    Latin hypercube sampling: the margin is
    the assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed inputs uniform on
    [0, 1] and assumed N = 10 scenarios, each
    input margin split into 10 equal strata with
    exactly one scenario per stratum and random
    pairing across inputs. For an assumed purely
    additive response f(x) = x (mean 0.5,
    variance 1/12), the Latin hypercube mean has
    standard error about 0.009129 against about
    0.091287 for simple random sampling of the
    same 10 scenarios -- variance factor 0.01,
    relative precision 100, bought entirely by
    stratifying the margin. Bigger designs buy
    more on paper (N = 5 standard error about
    0.025820, factor 0.04; N = 20 about 0.003227,
    factor 0.0025; N = 50 about 0.000816, factor
    0.0004), and a two-input additive response
    f = (x + y) / 2 keeps the same factor (about
    0.006455 against about 0.064550). The gain
    is rented from additivity: a non-monotone
    assumed response f = (x - 0.5) squared keeps
    only part of it (standard error about
    0.005249 against about 0.023570, variance
    factor about 0.0496), and a pure-interaction
    assumed response f = (x - 0.5)(y - 0.5), with
    no main effects to stratify, is slightly
    worse than simple random sampling (about
    0.027750 against about 0.026352, variance
    factor about 1.109) -- the hypercube
    stratifies margins, not the joint space:
    with N = 10 in 2 inputs only 10 of 100 joint
    cells are occupied (10 percent), and in 5
    inputs 10 of 100,000 (0.01 percent). What it
    does guarantee is marginal coverage: simple
    random sampling of 10 misses the top decile
    of an input entirely with probability about
    34.868 percent and the top 5 percent with
    about 59.874 percent, where the hypercube
    misses neither by construction. Pairing is a
    design choice with teeth: random pairing
    leaves sample correlation between inputs
    with standard deviation about 0.333 at
    N = 10, sorted pairing forces correlation 1
    and reads the interaction response at about
    0.083333 against a true mean of 0, and
    anti-sorted pairing reads about -0.0825;
    correlation control and maximin spacing are
    extra promises, not defaults. Centered
    (midpoint) strata remove jitter but reopen
    bias: exact for f(x) = x, yet the midpoint
    mean of (x - 0.5) squared reads 0.0825
    against a true 0.083333, 1 percent low. A
    single hypercube also carries no unbiased
    standard-error estimate of its own:
    replicating 5 hypercubes of 10 (50 scenarios)
    reads standard error about 0.004082 for
    f(x) = x against about 0.000816 for one
    hypercube of 50 -- variance 25 times larger,
    the price of an error bar with 4 degrees of
    freedom (t multiplier about 2.776 against
    1.96). A target standard error of an assumed
    0.01 for f(x) = x needs N of about 9.410
    (10 whole scenarios) against about 833.333
    simple random scenarios (834 whole).
    Imperfect classification scales the reading
    down together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective Latin-hypercube control multiplies
    down: nominal 100 percent times assumed
    additivity-evidence share of 80 percent
    times assumed pairing-and-strata documented
    share of 70 percent times assumed acted-on
    share of 75 percent reads 42 percent
    effective. No value states any real lot or
    supplier.



Reading: Latin hypercube sampling buys precision by
stratifying margins -- variance factor 0.01 here at the
same 10 scenarios for an additive response -- but the
gain is rented from additivity: a non-monotone response
keeps only part of it, a pure interaction is slightly
worse than simple random sampling, joint cells stay
mostly empty as inputs multiply, pairing choices can
force correlation and bias, centered strata reopen
bias, and a single hypercube carries no error bar of
its own. Consequences for the plan: additivity evidence,
scenarios and strata, distribution and stratum cut,
pairing and correlation control, jittered or centered
strata, joint against marginal coverage, replication
and degrees of freedom, non-monotone and interaction
readings, inspector sensitivity and effective control,
all declared.

Leitura: a amostragem por hipercubo latino compra
precisão estratificando margens — fator de variância
0,01 aqui com os mesmos 10 cenários para uma resposta
aditiva — mas o ganho é alugado da aditividade: uma
resposta não monotônica guarda só parte dele, uma
interação pura é ligeiramente pior que a amostragem
aleatória simples, as células conjuntas ficam quase
todas vazias quando os insumos se multiplicam, escolhas
de emparelhamento podem forçar correlação e viés,
estratos centrados reabrem viés e um único hipercubo
não carrega barra de erro própria. Consequências para o
plano: evidência de aditividade, cenários e estratos,
distribuição e corte dos estratos, emparelhamento e
controle de correlação, estratos sorteados ou centrados,
cobertura conjunta contra marginal, replicação e graus
de liberdade, leituras não monotônica e de interação,
sensibilidade do inspetor e controle efetivo, tudo
declarado.

## Antithetic variates: the reflection is the assumption / Variáveis antitéticas: a reflexão é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True mean / Média verdadeira |
|---|---:|---:|
| Antithetic 10 pairs, linear f(x) = x / Antitético 10 pares, linear f(x) = x | standard error 0 / erro-padrão 0 | 0.5 / 0,5 |
| Simple random sampling of 20 / Amostragem aleatória simples de 20 | standard error about 0.064550 / erro-padrão de cerca de 0,064550 | 0.5 / 0,5 |
| Antithetic, monotone f(x) = x squared / Antitético, monotônica f(x) = x ao quadrado | standard error about 0.023570, variance factor 0.125 / erro-padrão de cerca de 0,023570, fator de variância 0,125 | 0.333333 / 0,333333 |
| Symmetric f(x) = (x - 0.5) squared / Simétrica f(x) = (x - 0,5) ao quadrado | standard error about 0.023570, worse than simple random about 0.016667 / erro-padrão de cerca de 0,023570, pior que aleatória simples de cerca de 0,016667 | 0.083333 / 0,083333 |
| Exponential response -ln(U) / Resposta exponencial -ln(U) | standard error about 0.133241, variance factor about 0.355066 / erro-padrão de cerca de 0,133241, fator de variância de cerca de 0,355066 | 1 / 1 |
| Rare indicator x above 0.99 / Indicador raro x acima de 0,99 | standard error about 0.022136, variance factor about 0.989899 / erro-padrão de cerca de 0,022136, fator de variância de cerca de 0,989899 | 0.01 / 0,01 |
| Wrong-centre reflection 1.2 - U, clipped / Reflexão de centro errado 1,2 - U, cortada | pair mean 0.59, 18 percent high / média de par 0,59, 18% alto | 0.5 / 0,5 |

    Antithetic variates: the reflection is
    the assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed input uniform on
    [0, 1] and assumed 20 evaluations arranged
    as 10 antithetic pairs (U, 1 - U), compared
    with simple random sampling of the same 20
    evaluations. For an assumed linear response
    f(x) = x (mean 0.5, variance 1/12) every
    pair mean is exactly 0.5, so the antithetic
    standard error is 0 against about 0.064550
    for simple random sampling -- perfect
    cancellation, bought entirely by the
    reflection. A monotone nonlinear assumed
    response f(x) = x squared (mean about
    0.333333, variance about 0.088889) keeps
    most of it: pair correlation about -0.875,
    variance factor 1 + rho = 0.125, standard
    error about 0.023570 against about 0.066667.
    More pairs buy the usual square root (5
    pairs about 0.033333, 25 pairs about
    0.014907, 50 pairs about 0.010541, always
    factor 0.125 for this response). The gain
    is rented from monotonicity: a symmetric
    assumed response f(x) = (x - 0.5) squared
    reflects onto itself, pair correlation 1,
    so 20 evaluations carry only 10 independent
    values and the standard error is about
    0.023570 against about 0.016667 for simple
    random sampling -- variance factor 2, worse
    than doing nothing. Between the poles the
    factor is exactly 1 + rho: rho of an
    assumed -0.5 halves the variance, rho 0
    breaks even, rho of an assumed 0.5 inflates
    variance by factor 1.5 (standard error
    about 1.225 times). Treating the 20
    evaluations as independent then lies about
    the error bar: in the symmetric case the
    naive standard error understates the true
    one by factor sqrt(2) and a nominal 95
    percent interval covers only about 83.423
    percent; the pair, not the evaluation, is
    the sampling unit. Reflection must also
    respect the distribution: for an assumed
    exponential response -ln(U) (mean 1,
    variance 1) the antithetic mate -ln(1 - U)
    gives pair correlation about -0.644934,
    variance factor about 0.355066 and standard
    error about 0.133241 against about 0.223607
    -- good, not perfect, because the response
    is monotone but skewed. Reflecting about
    the wrong centre breaks support: an assumed
    reflection 1.2 - U leaves [0, 1] for 20
    percent of draws, and clipping it back
    reads pair mean 0.59 against a true 0.5,
    18 percent high, before any response is
    applied. Rare events barely notice the
    trick: for an assumed indicator x above
    0.99 (mean 0.01) the antithetic standard
    error is about 0.022136 against about
    0.022249 simple random, variance factor
    about 0.989899, still a relative standard
    error of about 221.359 percent -- reflection
    does not manufacture tail observations. A
    target standard error of an assumed 0.01
    for f(x) = x squared needs about 111.111
    antithetic evaluations (112 whole, 56
    pairs) against about 888.889 simple random
    (889 whole). Imperfect classification
    scales the reading down together: inspector
    sensitivity of an assumed 90/50 percent
    recognises 45/25 of an assumed 50 defective
    units in scope. Effective antithetic
    control multiplies down: nominal 100
    percent times assumed monotonicity-evidence
    share of 80 percent times assumed
    pairing-and-reflection documented share of
    70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.




Reading: antithetic variates buy precision by
reflection -- exact cancellation for a linear
response and variance factor 0.125 here for a monotone
quadratic at the same 20 evaluations -- but the gain is
rented from monotonicity: a symmetric response reflects
onto itself and is worse than simple random sampling by
variance factor 2, treating evaluations as independent
lies about the error bar, a wrong reflection centre
breaks support and biases the mean, and rare events
barely notice the trick. Consequences for the plan:
monotonicity evidence, pairs against evaluations,
reflection rule and centre, distribution respected, pair
correlation achieved, symmetric and rare-event readings,
pair-unit error bar, inspector sensitivity and effective
control, all declared.

Leitura: as variáveis antitéticas compram precisão por
reflexão — cancelamento exato para uma resposta linear
e fator de variância 0,125 aqui para uma quadrática
monotônica nas mesmas 20 avaliações — mas o ganho é
alugado da monotonicidade: uma resposta simétrica
reflete sobre si mesma e é pior que a amostragem
aleatória simples por fator de variância 2, tratar
avaliações como independentes mente sobre a barra de
erro, um centro de reflexão errado quebra o suporte e
viesa a média, e eventos raros mal percebem o truque.
Consequências para o plano: evidência de
monotonicidade, pares contra avaliações, regra e centro
da reflexão, distribuição respeitada, correlação do par
alcançada, leituras simétrica e de evento raro, barra
de erro por unidade de par, sensibilidade do inspetor e
controle efetivo, tudo declarado.


## Control variates: the known mean is the assumption / Variáveis de controle: a média conhecida é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True mean / Média verdadeira |
|---|---:|---:|
| Control variate, beta 1, 20 evaluations / Variável de controle, beta 1, 20 avaliações | standard error about 0.016667, variance factor 0.0625 / erro-padrão de cerca de 0,016667, fator de variância 0,0625 | 0.333333 / 0,333333 |
| Simple random sampling of 20 / Amostragem aleatória simples de 20 | standard error about 0.066667 / erro-padrão de cerca de 0,066667 | 0.333333 / 0,333333 |
| Correlation rho 0.5 / Correlação rho 0,5 | variance factor 0.75 / fator de variância 0,75 | 0.333333 / 0,333333 |
| Beta 2, double the optimum / Beta 2, o dobro do ótimo | variance factor exactly 1, no gain / fator de variância exatamente 1, ganho nenhum | 0.333333 / 0,333333 |
| Beta -1, wrong sign / Beta -1, sinal errado | standard error about 0.130171, variance factor 3.8125 / erro-padrão de cerca de 0,130171, fator de variância 3,8125 | 0.333333 / 0,333333 |
| Known mean wrong by 0.05 / Média conhecida errada em 0,05 | bias 15 percent of the mean, nominal 95 percent coverage about 14.917 percent / viés de 15% da média, cobertura nominal de 95% de cerca de 14,917% | 0.333333 / 0,333333 |
| Noisy control, noise variance equal to control variance / Controle ruidoso, variância de ruído igual à do controle | variance factor 0.531250, standard error about 0.048591 / fator de variância 0,531250, erro-padrão de cerca de 0,048591 | 0.333333 / 0,333333 |

    Control variates: the known mean is the
    assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed input uniform on
    [0, 1], assumed response Y = U squared (mean
    about 0.333333, variance about 0.088889),
    assumed control C = U whose mean 0.5 is
    known exactly, and assumed 20 evaluations
    with estimator Ybar - beta (Cbar - 0.5). The
    covariance is 1/12 and the correlation about
    0.968246, so the optimal beta is exactly 1,
    the residual variance is 1/180 (about
    0.005556), the variance factor 1 - rho
    squared is 0.0625 and the standard error is
    about 0.016667 against about 0.066667 for
    simple random sampling -- sixteen times less
    variance, rented entirely from the
    correlation and the known mean. More
    evaluations buy the usual square root (5
    evaluations about 0.033333, 50 about
    0.010541, 100 about 0.007454, always factor
    0.0625 for this pair). The correlation
    ladder is unforgiving below the top: rho of
    an assumed 0/0.5/0.8/0.9/0.95/0.99 gives
    variance factor
    1/0.75/0.36/0.19/0.0975/0.0199 and standard
    error ratio about
    1/0.866025/0.6/0.435890/0.312250/0.141067,
    so a control correlated only 0.5 buys less
    than a quarter of the variance. Beta
    misspecification is a symmetric parabola
    around the optimum: beta of an assumed 0.5
    or 1.5 both give factor 0.296875 and
    standard error about 0.036324, beta 2
    (double the optimum) gives factor exactly 1
    -- no gain at all -- and beta -1 (wrong
    sign) gives factor 3.8125 and standard error
    about 0.130171, worse than doing nothing.
    The known mean is the load-bearing premise:
    if it is wrong by an assumed delta of
    0.01/0.02/0.05 the bias is beta times delta,
    3/6/15 percent of the true mean, the root
    mean square error is about
    0.019437/0.026034/0.052705 and a nominal 95
    percent interval covers only about
    90.785/77.558/14.917 percent -- variance
    shrinks with n but bias does not, so a
    bigger sample makes the coverage worse, not
    better. Estimating beta from an independent
    pilot of assumed size m (fixed-design pilot
    premise) inflates variance by factor 1 +
    1/m: m of 5/10/20/100 gives standard error
    about 0.018257/0.017480/0.017078/0.016750. A
    noisy control spends the correlation: noise
    variance of an assumed 0.25/1/3 times the
    control variance gives factor
    0.25/0.531250/0.765625, shrinks the optimal
    beta to 0.8/0.5/0.25 and gives standard
    error about 0.033333/0.048591/0.058333. Cost
    decides whether the trick pays: a control
    that doubles the cost per evaluation halves
    n to 10 and the standard error is still
    about 0.023570 against about 0.066667 simple
    random, break-even cost multiplier 16 here
    but only about 1.333 at rho 0.5. A target
    standard error of an assumed 0.01 needs
    about 55.556 control-variate evaluations (56
    whole) against about 888.889 simple random
    (889 whole). Imperfect classification scales
    the reading down together: inspector
    sensitivity of an assumed 90/50 percent
    recognises 45/25 of an assumed 50 defective
    units in scope. Effective control-variate
    control multiplies down: nominal 100 percent
    times assumed correlation-evidence share of
    80 percent times assumed known-mean
    documented share of 70 percent times assumed
    acted-on share of 75 percent reads 42
    percent effective. No value states any real
    lot or supplier.




Reading: control variates buy precision from a correlated control with a known mean -- variance factor 0.0625 here at the same 20 evaluations -- but the gain is rented from the correlation and that known mean: rho 0.5 buys less than a quarter of the variance, double the optimal beta buys nothing, the wrong sign is worse than doing nothing, a wrong known mean biases every reading and bigger samples make coverage worse, and a noisy or costly control spends the gain. Consequences for the plan: correlation evidence, control and known mean and its provenance, beta and its pilot, correlation achieved, control noise and cost, wrong-mean bias, beta-misspecification and coverage readings, inspector sensitivity and effective control, all declared.

Leitura: as variáveis de controle compram precisão de um controle correlacionado com média conhecida — fator de variância 0,0625 aqui nas mesmas 20 avaliações — mas o ganho é alugado da correlação e dessa média conhecida: rho 0,5 compra menos de um quarto da variância, o dobro do beta ótimo não compra nada, o sinal errado é pior que não fazer nada, uma média conhecida errada viesa toda leitura e amostras maiores pioram a cobertura, e um controle ruidoso ou caro gasta o ganho. Consequências para o plano: evidência de correlação, controle e média conhecida e sua procedência, beta e seu piloto, correlação alcançada, ruído e custo do controle, viés por média errada, leituras de beta mal especificado e de cobertura, sensibilidade do inspetor e controle efetivo, tudo declarado.


## Importance sampling: the proposal is the assumption / Amostragem por importância: a proposta é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True p / p verdadeiro |
|---|---:|---:|
| Proposal N(3, 1), 10000 evaluations / Proposta N(3, 1), 10000 avaliações | standard error about 0.000025, variance factor about 0.004579, about 2279.376 effective samples / erro-padrão de cerca de 0,000025, fator de variância de cerca de 0,004579, cerca de 2279,376 amostras efetivas | 0.001350 / 0,001350 |
| Simple random sampling of 10000 / Amostragem aleatória simples de 10000 | standard error about 0.000367, relative about 27.199 percent / erro-padrão de cerca de 0,000367, relativo de cerca de 27,199% | 0.001350 / 0,001350 |
| Overshoot proposal mu 6 / Proposta exagerada mu 6 | hit rate 99.865 percent, variance factor about 0.359578, about 37.451 effective samples / taxa de acerto de 99,865%, fator de variância de cerca de 0,359578, cerca de 37,451 amostras efetivas | 0.001350 / 0,001350 |
| Narrow proposal sigma 0.5 / Proposta estreita sigma 0,5 | variance infinite / variância infinita | 0.001350 / 0,001350 |
| Proposal capped at x 4 / Proposta com teto em x 4 | bias low about 2.346 percent of p, nominal 95 percent coverage about 75.278 percent / viés para baixo de cerca de 2,346% de p, cobertura nominal de 95% de cerca de 75,278% | 0.001350 / 0,001350 |
| Defensive mixture, share 0.1 / Mistura defensiva, parcela 0,1 | every weight capped at 10 / todo peso limitado a 10 | 0.001350 / 0,001350 |

    Importance sampling: the proposal is the
    assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed target: estimate
    p = P(X > 3) for X standard normal, p about
    0.001350, with assumed 10000 evaluations.
    Simple random sampling reads standard error
    about 0.000367, relative about 27.199
    percent, and only about 13.499 effective
    samples, because almost every draw misses
    the tail. An assumed proposal N(mu, 1)
    reweights each hit by phi(x)/phi(x - mu);
    its second moment is exactly exp(mu squared)
    times P(Z > 3 + mu). Centring on the tail
    (mu 3, assumed) hits 50 percent of draws,
    variance factor about 0.004579 against
    simple random, standard error about
    0.000025, relative about 1.840 percent and
    about 2279.376 effective samples -- about
    218.412 times less variance, rented
    entirely from the proposal. The mu ladder
    is a valley, not a ramp: mu 0/1/2/3/4/5/6
    gives variance factor about
    1/0.062511/0.010258/0.004579/0.007084/
    0.031876/0.359578, so overshooting to mu 6
    hits 99.865 percent of draws yet keeps only
    about 37.451 effective samples, because the
    weights, not the hits, carry the estimate:
    at mu 3 the weight falls from about
    0.011109 at x 3 to about 0.000001371 at
    x 6, and reading the unweighted hit rate
    0.5 as the answer overstates p by factor
    about 370.398. Proposal width has a cliff:
    with assumed proposal N(3, sigma squared)
    the variance is finite only for sigma above
    1/sqrt(2), about 0.707107; sigma 0.75/0.9/
    1/1.5/2 gives factor about 0.003186/
    0.004017/0.004579/0.007427/0.010301, so
    narrower looks better right up to sigma 0.5,
    where the variance is infinite and the
    sample variance still looks calm until one
    rare huge weight arrives. Support is the
    other load-bearing premise: an assumed
    proposal capped at x 4 never sees
    P(X > 4), biasing the reading low by about
    2.346 percent of p and dropping nominal 95
    percent coverage to about 75.278 percent
    at this standard error; a cap at 3.5 biases
    low by about 17.233 percent, a cap at 5 by
    about 0.021 percent, and no sample size
    repairs a region the proposal cannot reach.
    A defensive mixture with assumed share 0.1
    of the original density caps every weight
    at 10 and the second moment at 10 p, a
    guarantee bought with some of the gain, not
    a repair for a badly centred proposal. A
    target relative standard error of an
    assumed 5 percent needs about 1354.866
    importance evaluations (1355 whole) against
    about 295918.678 simple random (295919
    whole); an assumed 1 percent needs about
    33871.661 (33872 whole) against about
    7397966.947 (7397967 whole). Imperfect
    classification scales the reading down
    together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective importance-sampling control
    multiplies down: nominal 100 percent times
    assumed proposal-evidence share of 80
    percent times assumed support-and-weights
    documented share of 70 percent times
    assumed acted-on share of 75 percent reads
    42 percent effective. No value states any
    real lot or supplier.



Reading: importance sampling buys rare-event precision from a proposal centred where the event lives — variance factor about 0.004579 here at the same 10000 evaluations — but the gain is rented from that proposal: overshooting the centre keeps the hits and loses the effective samples, a too-narrow width has infinite variance behind a calm sample variance, a support cap biases every reading no sample size repairs, and the unweighted hit rate overstates the answer by orders of magnitude. Consequences for the plan: proposal evidence, centre and width and their provenance, weights and effective sample size, hit rate against weighted reading, support cap, defensive share, infinite-variance and overshoot readings, inspector sensitivity and effective control, all declared.

Leitura: a amostragem por importância compra precisão de evento raro de uma proposta centrada onde o evento vive — fator de variância de cerca de 0,004579 aqui nas mesmas 10000 avaliações — mas o ganho é alugado dessa proposta: exagerar o centro guarda os acertos e perde as amostras efetivas, uma largura estreita demais tem variância infinita atrás de uma variância amostral calma, um teto de suporte viesa toda leitura que nenhum tamanho de amostra conserta, e a taxa de acerto não ponderada superestima a resposta por ordens de magnitude. Consequências para o plano: evidência da proposta, centro e largura e sua procedência, pesos e tamanho efetivo de amostra, taxa de acerto contra leitura ponderada, teto do suporte, parcela defensiva, leituras de variância infinita e de excesso de centro, sensibilidade do inspetor e controle efetivo, tudo declarado.


## Rejection sampling: the envelope is the assumption / Amostragem por rejeição: o envelope é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True mean / Média verdadeira |
|---|---:|---:|
| Exact envelope M 2, uniform proposal / Envelope exato M 2, proposta uniforme | acceptance 0.5, about 2000 proposals per 1000 accepted / aceitação 0,5, cerca de 2000 propostas por 1000 aceitos | about 0.666667 / cerca de 0,666667 |
| Envelope too high, M 10 / Envelope alto demais, M 10 | acceptance 0.1, unbiased / aceitação 0,1, sem viés | about 0.666667 / cerca de 0,666667 |
| Envelope too low, M 1.5 / Envelope baixo demais, M 1,5 | acceptance 0.625, mean 0.65, bias -2.5 percent / aceitação 0,625, média 0,65, viés de -2,5% | about 0.666667 / cerca de 0,666667 |
| Envelope too low, M 1 / Envelope baixo demais, M 1 | acceptance 0.75, mean about 0.611111, bias about -8.333 percent / aceitação 0,75, média de cerca de 0,611111, viés de cerca de -8,333% | about 0.666667 / cerca de 0,666667 |
| Pilot maximum, pilot 9 / Máximo de piloto, piloto 9 | envelope about 1.8, acceptance about 0.55, bias about -0.455 percent / envelope de cerca de 1,8, aceitação de cerca de 0,55, viés de cerca de -0,455% | about 0.666667 / cerca de 0,666667 |
| Truncated support [0, 0.9] / Suporte truncado [0, 0,9] | acceptance 0.5, mean 0.6, bias -10 percent / aceitação 0,5, média 0,6, viés de -10% | about 0.666667 / cerca de 0,666667 |

    Rejection sampling: the envelope is the
    assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed target density
    f(x) = 2x on [0, 1] (mean 2/3, about
    0.666667; variance 1/18, about 0.055556),
    assumed proposal uniform on [0, 1] and
    assumed envelope M = 2, the exact maximum
    of f/g. Acceptance probability is exactly
    1/M = 0.5: an assumed 1000 accepted draws
    need about 2000 proposals on average
    (negative-binomial standard deviation about
    44.721), an assumed 2000 proposals accept
    about 1000 (binomial standard deviation
    about 22.361), and the mean of 1000 accepted
    reads standard error about 0.007454 -- the
    rejected half buys exactness, not precision.
    Steepness is the price: for assumed targets
    f_k(x) = (k+1) x^k the envelope is k+1 and
    acceptance 1/(k+1), so k 0/1/2/3/5/9 accepts
    1/0.5/about 0.333/0.25/about 0.167/0.1 while
    the mean rises 0.5/about 0.667/0.75/0.8/
    about 0.857/about 0.909. An envelope set too
    high is honest waste: assumed M 3/4/10
    accepts about 0.333/0.25/0.1, needs about
    3000/4000/10000 proposals per assumed 1000
    accepted and stays unbiased. An envelope set
    too low is silent bias wearing a better
    acceptance rate: assumed M 1.9/1.5/1 caps
    the sampled density at min(2x, M), accepts
    0.525/0.625/0.75 -- better than the correct
    0.5 -- yet reads mean about 0.665873/0.65/
    about 0.611111, bias about -0.119/-2.5/
    -8.333 percent, and P(X > 0.9) about
    0.187970/0.16/about 0.133333 against the
    true 0.19, about -1.068/-15.789/-29.825
    percent, because the cap bites exactly where
    the target is largest and no accepted-sample
    diagnostic sees the missing peak. Learning
    the envelope from a pilot maximum repeats
    the error: plugging in the expected maximum
    of an assumed pilot of 9/99 uniform draws
    gives M about 1.8/1.98, always below 2,
    acceptance about 0.55/0.505 and mean bias
    about -0.455/-0.005 percent (plug-in at the
    expected maximum, not the expected bias).
    Support is the other load-bearing premise:
    an assumed proposal uniform only on [0, 0.9]
    with its exact envelope 1.62 still accepts
    0.5, yet reads mean 0.6, bias -10 percent,
    and P(X > 0.9) exactly 0 against 0.19 -- a
    perfect acceptance rate over the wrong
    region. A target standard error of an
    assumed 0.01 needs about 555.556 accepted
    draws (556 whole), about 1111.111 proposals
    at M 2; an assumed 0.005 needs about
    2222.222 accepted (2223 whole), about
    4444.444 proposals, and every proposal
    evaluation, accepted or not, is paid for.
    An unnormalised target changes only the
    rate, not the shape: if f integrates to an
    assumed 0.9 instead of 1, acceptance at
    M 2 reads 0.45 and accepted draws still
    follow f/0.9. Imperfect classification
    scales the reading down together: inspector
    sensitivity of an assumed 90/50 percent
    recognises 45/25 of an assumed 50 defective
    units in scope. Effective rejection-sampling
    control multiplies down: nominal 100 percent
    times assumed envelope-evidence share of 80
    percent times assumed support-and-acceptance
    documented share of 70 percent times
    assumed acted-on share of 75 percent reads
    42 percent effective. No value states any
    real lot or supplier.



Reading: rejection sampling buys exact draws from a hard target with an envelope that bounds it everywhere — acceptance 0.5 here — but the exactness is rented from that envelope and its support: too high is honest waste, too low is silent bias wearing a better acceptance rate, a pilot maximum is always below the true bound, and a truncated support can accept at the perfect rate over the wrong region. Consequences for the plan: envelope evidence and value and its provenance, acceptance rate against sampled mean and tail, pilot-maximum and truncated-support readings, too-low and too-high envelope readings, inspector sensitivity and effective control, all declared.

Leitura: a amostragem por rejeição compra sorteios exatos de um alvo difícil com um envelope que o limita em toda parte — aceitação 0,5 aqui — mas a exatidão é alugada desse envelope e de seu suporte: alto demais é desperdício honesto, baixo demais é viés silencioso vestindo uma taxa de aceitação melhor, um máximo de piloto está sempre abaixo do limite verdadeiro, e um suporte truncado pode aceitar na taxa perfeita sobre a região errada. Consequências para o plano: evidência e valor do envelope e sua procedência, taxa de aceitação contra média e cauda amostradas, leituras de máximo de piloto e de suporte truncado, leituras de envelope baixo demais e alto demais, sensibilidade do inspetor e controle efetivo, tudo declarado.


## Quasi-Monte Carlo: the discrepancy is the assumption / Quase-Monte Carlo: a discrepância é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | True integral / Integral verdadeira |
|---|---:|---:|
| Smooth x squared, N 100 / x ao quadrado suave, N 100 | about 0.333325, error about -0.000008333 / cerca de 0,333325, erro de cerca de -0,000008333 | about 0.333333 / cerca de 0,333333 |
| Step above 0.9155, N 10 / Degrau acima de 0,9155, N 10 | 0.1, error +0.0155 / 0,1, erro de +0,0155 | 0.0845 / 0,0845 |
| Periodic k 10, N 10 / Periódico k 10, N 10 | exactly 0, naive standard error 0 / exatamente 0, erro-padrão ingênuo 0 | 1 / 1 |
| Periodic k 20, N 10 / Periódico k 20, N 10 | exactly 2, bias +100 percent / exatamente 2, viés de +100% | 1 / 1 |
| Singular 1/sqrt(x), N 100 / Singular 1/raiz(x), N 100 | about 1.939512, bias about -3.024 percent / cerca de 1,939512, viés de cerca de -3,024% | 2 / 2 |
| Koksma-Hlawka factor, N 1000, d 5 / Fator de Koksma-Hlawka, N 1000, d 5 | about 15.728, vacuous / cerca de 15,728, vazio | bound below 1 to bind / limite abaixo de 1 para valer |

    Quasi-Monte Carlo: the discrepancy is the
    assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed deterministic
    midpoint points (i + 0.5)/N on [0, 1] stand
    in for a low-discrepancy sequence. On a
    smooth assumed integrand f(x) = x squared
    (true integral 1/3, about 0.333333) the
    reading at assumed N 10/100/1000 is
    0.3325/0.333325/about 0.33333325, error
    about -0.000833/-0.000008333/-0.0000000833:
    error falls as 1/(12 N squared), while
    ordinary Monte Carlo at the same N reads
    standard error about 0.094281/0.029814/
    0.009428, about 113/3578/113591 times the
    deterministic error. An assumed absolute
    error target of 0.001 needs N of about
    9.129 (10 whole points) here against about
    88888.889 Monte Carlo draws (88889 whole)
    for a standard error of 0.001 -- and a
    standard error is not an error bound. The
    gain is rented from smoothness. An assumed
    step f(x) = 1 above x 0.9155 (true integral
    0.0845) reads 0.1/0.08/0.084/0.0845 at
    assumed N 10/100/1000/10000, error about
    +0.0155/-0.0045/-0.0005/0: only order 1/N,
    sign flipping with alignment, and the exact
    reading at 10000 is alignment luck, not a
    rate. Periodicity aliases outright: an
    assumed f(x) = 1 + cos(2 pi k x) (true
    integral 1) at assumed N 10 reads exactly
    1 at k 5, exactly 0 at k 10 and exactly 2
    at k 20, bias -100/+100 percent, with every
    sampled value identical, so the naive
    independent-sample standard error reads 0
    while the error is 1, and rerunning the
    same points reproduces the same wrong
    answer exactly. A singularity decays
    slowly: an assumed f(x) = 1/sqrt(x) (true
    integral 2) reads about 1.808922/1.939512/
    1.980871 at assumed N 10/100/1000, bias
    about -9.554/-3.024/-0.956 percent, roughly
    a factor 3.162 per tenfold N, while the
    milder assumed f(x) = sqrt(x) (true about
    0.666667) errs only about +0.001717/
    +0.000059/+0.000002. Dimension taxes the
    guarantee: an assumed grid of 10 points a
    dimension costs 10/100/1000/10000/100000
    points in 1/2/3/4/5 dimensions and even 2
    a dimension costs 1024 in 10 dimensions
    and 1048576 in 20, and the Koksma-Hlawka
    discrepancy factor (ln N) to the d over N
    at assumed N 1000 reads about 0.006908/
    0.047717/15.728/247382.763 in 1/2/5/10
    dimensions, vacuous above 1 before the
    integrand variation is even multiplied in;
    low-discrepancy sequences beat a grid, but
    no bound survives dimension and variation
    unexamined. The error bar is the other
    premise: treating the points as independent
    overstates the smooth-case error about
    3595.5 times at assumed N 100 (naive
    standard error about 0.029963 against
    actual error about 0.000008333) and
    understates the aliased case to exactly 0,
    so one deterministic run carries no honest
    standard error of its own; randomised
    replicates buy one at a price, an assumed
    10 scrambles giving 9 degrees of freedom
    and a t multiplier of about 2.262 against
    1.96, about 15.4 percent wider. Imperfect
    classification scales the reading down
    together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective quasi-Monte Carlo control
    multiplies down: nominal 100 percent times
    assumed smoothness-and-variation evidence
    share of 80 percent times assumed
    sequence-and-dimension documented share of
    70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.



Reading: quasi-Monte Carlo buys very fast convergence on a smooth, low-dimensional integrand — error about 0.000008333 at N 100 here against a Monte Carlo standard error of about 0.029814 — but the rate is rented from smoothness, dimension and non-periodicity: a step drops it to order 1/N with alignment luck, a period matched to the points aliases to exactly 0 or 2 with a naive error bar of 0, a singularity decays only about 3.162-fold per tenfold N, and the discrepancy bound is vacuous in 5 dimensions at N 1000. Consequences for the plan: smoothness and variation evidence, sequence, points and dimension, discontinuity, singularity and periodicity readings, randomised replicates and degrees of freedom, naive error-bar ban, inspector sensitivity and effective control, all declared.

Leitura: o quase-Monte Carlo compra convergência muito rápida num integrando suave e de baixa dimensão — erro de cerca de 0,000008333 com N 100 aqui contra erro-padrão de Monte Carlo de cerca de 0,029814 — mas a taxa é alugada da suavidade, da dimensão e da não periodicidade: um degrau a derruba para ordem 1/N com sorte de alinhamento, um período casado com os pontos faz aliasing para exatamente 0 ou 2 com barra de erro ingênua de 0, uma singularidade decai só cerca de 3,162 vezes por dez vezes N, e o limite de discrepância é vazio em 5 dimensões com N 1000. Consequências para o plano: evidência de suavidade e variação, sequência, pontos e dimensão, leituras de descontinuidade, singularidade e periodicidade, réplicas aleatorizadas e graus de liberdade, proibição da barra de erro ingênua, sensibilidade do inspetor e controle efetivo, tudo declarado.


## Markov chain Monte Carlo: the mixing is the assumption / Monte Carlo por cadeias de Markov: a mistura é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| 10000 draws, rho 0.99 / 10000 sorteios, rho 0,99 | effective size about 50.251, MCSE about 0.141067 / tamanho efetivo de cerca de 50,251, erro de cerca de 0,141067 | effective size 10000, MCSE 0.01 / tamanho efetivo 10000, erro 0,01 |
| Nominal 95 percent interval, rho 0.99 / Intervalo nominal de 95%, rho 0,99 | covers about 11.05 percent / cobre cerca de 11,05% | covers 95 percent / cobre 95% |
| Burn-in 100 discarded, rho 0.99, offset 5 sd / Burn-in de 100 descartados, rho 0,99, deslocamento de 5 desvios | offset still about 1.830162 sd / deslocamento ainda de cerca de 1,830162 desvios | offset gone / deslocamento sumido |
| Thinning every 100, rho 0.99 / Thinning de 1 em 100, rho 0,99 | effective size about 46.409 / tamanho efetivo de cerca de 46,409 | cleaner sample, more information / amostra mais limpa, mais informação |
| Mode switch 0.0001 a step, 10000 draws / Troca de modo de 0,0001 por passo, 10000 sorteios | never switches about 36.786 percent / nunca troca cerca de 36,786% | both modes explored / ambos os modos explorados |
| Two chains stuck in same mode / Duas cadeias presas no mesmo modo | R-hat about 1.0, mean 3 below truth / R-hat de cerca de 1,0, média 3 abaixo da verdade | converged / convergiu |

    Markov chain Monte Carlo: the mixing is the
    assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. An assumed chain of
    10000 draws from a target with standard
    deviation 1 and assumed lag-1 autocorrelation
    rho has integrated autocorrelation time
    (1 + rho)/(1 - rho): rho 0/0.5/0.9/0.99/0.999
    reads time 1/3/19/199/1999, effective sample
    size about 10000/3333.333/526.316/50.251/
    5.003 and Monte Carlo standard error about
    0.01/0.017321/0.043589/0.141067/0.447102 --
    10000 correlated draws at rho 0.99 carry
    about as much information about the mean as
    50 independent ones, and the naive
    independent-sample standard error understates
    the truth by a factor of about 1/1.732/4.359/
    14.107/44.71, so a nominal 95 percent
    interval built on it covers only about
    95/74.22/34.704/11.05/3.497 percent. A Monte
    Carlo standard error target of an assumed
    0.01 at rho 0.99 needs about 1990000 draws,
    199 times the naive 10000. Negative
    autocorrelation would help -- assumed rho
    -0.5 reads time about 0.333, effective size
    30000 and error about 0.005774 -- but a
    random-walk chain does not deliver it for
    free. Burn-in is rented from the same rho:
    an assumed starting offset of 5 standard
    deviations at rho 0.99 still stands at about
    5/1.830162/0.032852/0.000216 after
    0/100/500/1000 discarded draws, biasing the
    mean of the next 10000 by about 0.05/
    0.018302/0.000329/0.000002, while at rho 0.9
    50 discarded draws already leave only about
    0.025769 -- a fixed burn-in number means
    nothing without rho. Thinning creates no
    information: at rho 0.99 keeping every
    1/10/50/100-th of 10000 draws retains
    10000/1000/200/100 draws with effective size
    about 50.251/50.209/49.22/46.409, never above
    the unthinned chain, so thinning only saves
    storage. Multimodality breaks what
    autocorrelation only taxes: an assumed target
    with equal modes at -3 and +3, each of
    standard deviation 1 (true mean 0, true
    standard deviation about 3.162), read by a
    chain that never leaves the left mode,
    reports mean -3 and within-chain standard
    deviation 1, missing half the target; with
    an assumed mode-switch probability of 0.0001
    a step, 10000 draws still never switch with
    probability about 36.786 percent (expected
    switches 1), and even 0.001 over 1000 draws
    never switches about 36.77 percent of the
    time, against about 0.004317 percent at
    0.01 over 1000. Convergence diagnostics
    share the blind spot: two assumed chains of
    10000 stuck in the same mode read R-hat
    about 1.0 while both sit 3 below the true
    mean, while chains stuck in opposite modes
    read R-hat about 4.359 -- the diagnostic
    sees disagreement, not a shared omission.
    Proposal scale trades one failure for
    another: random-walk Metropolis on an
    assumed standard normal target with assumed
    proposal standard deviation 0.1/0.5/1/2.38/
    5/10 accepts about 96.82/84.404/70.483/
    44.491/24.224/12.567 percent of proposals,
    so near-total acceptance means tiny steps
    and slow mixing, near-total rejection means
    the same point repeated, and the familiar
    acceptance guideline is dimension-dependent,
    not a universal constant. Imperfect
    classification scales the reading down
    together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective Markov chain Monte Carlo control
    multiplies down: nominal 100 percent times
    assumed mixing-and-modes evidence share of
    80 percent times assumed chain-and-diagnostic
    documented share of 70 percent times assumed
    acted-on share of 75 percent reads 42
    percent effective. No value states any real
    lot or supplier.



Reading: Markov chain Monte Carlo buys draws from a hard target with a chain that must mix — 10000 draws here — but the information is rented from the mixing: at rho 0.99 the effective size is about 50.251 and a nominal 95 percent naive interval covers about 11.05 percent, burn-in and thinning cannot manufacture independence, a chain that never leaves one of two modes reports mean -3 against a true 0 while R-hat reads about 1.0, and proposal scale only trades tiny steps against repeated points. Consequences for the plan: mixing and modes evidence, autocorrelation time and effective sample size, burn-in against autocorrelation, thinning, mode-switch, stuck-chain and diagnostic blind-spot readings, proposal scale and acceptance against dimension, inspector sensitivity and effective control, all declared.

Leitura: o Monte Carlo por cadeias de Markov compra sorteios de um alvo difícil com uma cadeia que precisa misturar — 10000 sorteios aqui — mas a informação é alugada da mistura: com rho 0,99 o tamanho efetivo é de cerca de 50,251 e um intervalo ingênuo nominal de 95% cobre cerca de 11,05%, burn-in e thinning não fabricam independência, uma cadeia que nunca sai de um de dois modos reporta média -3 contra 0 verdadeiro enquanto o R-hat lê cerca de 1,0, e a escala da proposta só troca passos minúsculos por pontos repetidos. Consequências para o plano: evidência de mistura e modos, tempo de autocorrelação e tamanho efetivo de amostra, burn-in contra a autocorrelação, leituras de thinning, troca de modo, cadeia presa e ponto cego do diagnóstico, escala da proposta e aceitação contra a dimensão, sensibilidade do inspetor e controle efetivo, tudo declarado.


## Sequential Monte Carlo: the degeneracy is the assumption / Monte Carlo sequencial: a degenerescência é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| 1000 particles, top weight 0.5 / 1000 partículas, maior peso 0,5 | effective size about 3.996 / tamanho efetivo de cerca de 3,996 | effective size 1000 / tamanho efetivo 1000 |
| Log-weight sd 2 / Desvio do log-peso 2 | effective size about 18.316 / tamanho efetivo de cerca de 18,316 | effective size 1000 / tamanho efetivo 1000 |
| 20 steps, per-step log-weight sd 0.5 / 20 passos, desvio do log-peso de 0,5 por passo | effective size about 6.738 / tamanho efetivo de cerca de 6,738 | effective size 1000 / tamanho efetivo 1000 |
| Bootstrap ratio 3, innovation offset 3 sd / Bootstrap razão 3, inovação deslocada 3 desvios | effective size about 9.398 / tamanho efetivo de cerca de 9,398 | sharp measurement, better estimate / medição nítida, estimativa melhor |
| Multinomial resampling, equal weights / Reamostragem multinomial, pesos iguais | about 632.305 distinct kept / cerca de 632,305 distintas mantidas | all 1000 kept / todas as 1000 mantidas |
| 20 equal-weight resamplings / 20 reamostragens de pesos iguais | about 231.868 distinct ancestors / cerca de 231,868 ancestrais distintos | 1000 lineages / 1000 linhagens |

    Sequential Monte Carlo: the degeneracy is the
    assumption.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. An assumed particle
    filter carries 1000 particles, but the count
    is not the information: with normalised
    weights the effective sample size is
    1/sum(w^2), so if one assumed particle holds
    weight 0.01/0.1/0.5/0.9/0.99 and the rest
    share the remainder equally, the effective
    size reads about 925/92.5/3.996/1.235/1.02 --
    1000 particles, one opinion. Log-weight
    spread is the tax rate: under the declared
    lognormal approximation effective size is
    about N exp(-sigma^2) for log-weight
    standard deviation sigma, reading about
    778.801/367.879/105.399/18.316 at assumed
    sigma 0.5/1/1.5/2, and the approximation
    falls below the floor of 1 at sigma 3, which
    means collapse onto about one particle, not
    a fractional one; holding an effective size
    of an assumed 500 then needs about
    1359/27299/4051542 particles at sigma 1/2/3,
    so particle count must be bought against
    measured weight spread, not declared alone.
    Degeneracy compounds without resampling: an
    assumed per-step log-weight standard
    deviation of 0.5 accumulates variance, and
    effective size reads about 367.879/135.335/
    49.787/6.738 after an assumed 4/8/12/20
    steps; dimension does the same in one step,
    an assumed log-weight variance of 0.25 a
    measurement dimension reading effective size
    about 778.801/367.879/82.085/6.738 at an
    assumed 1/4/10/20 dimensions, again below
    the floor by 40. The bootstrap proposal is
    where the spread is born: proposing from the
    dynamics and weighting by the measurement,
    with assumed proposal-to-measurement
    standard-deviation ratio r, the exact
    Gaussian effective-size ratio
    sqrt(1+2r^2)/(1+r^2) reads effective size
    about 866.025/435.89/140.371/47.101 at r
    1/3/10/30 even when the measurement lands
    dead centre, and an assumed innovation
    offset of 1/2/3/5 proposal standard
    deviations at r 3 cuts it to about
    284.597/79.212/9.398 and below the floor --
    a sharp measurement arriving where few
    particles are is precisely the informative
    case the bootstrap filter handles worst, so
    proposal, auxiliary or optimal-proposal
    evidence is a premise, not a detail.
    Resampling restores equal weights and taxes
    diversity: multinomial resampling of 1000
    equal particles keeps only about 632.305
    distinct particles in expectation, loses
    about 367.695, and leaves a given particle
    with no copy about 36.77 percent of the
    time, while systematic resampling of equal
    weights keeps all 1000 distinct in the ideal
    case, so the resampling scheme is declared,
    not assumed; and ancestry still coalesces,
    a declared conditional-expectation recurrence
    reading about 632.305/502.426/360.596/
    285.001/231.868 distinct original ancestors
    after an assumed 1/2/5/10/20 equal-weight
    resamplings, so smoothed trajectories and
    early-state estimates rest on far fewer
    lineages than the current effective size
    suggests. Tempering buys the spread back at
    a price: an assumed total log-weight
    variance of 4 split into 1/2/4/8/16 bridging
    steps reads per-step effective size about
    18.316/135.335/367.879/606.531/778.801, at
    the cost of that many resampling and
    rejuvenation rounds whose mixing is itself
    an assumption. Collapse also falsifies the
    reported spread: one surviving particle
    reports standard deviation 0 against an
    assumed true 1, and duplicated particles are
    copies, not independent confirmations; and
    the arithmetic itself has a floor, weights
    computed outside log space underflowing to
    exactly 0 below a log weight of about
    -744.44, so log-sum-exp normalisation is
    required, not hygiene. Imperfect
    classification scales the reading down
    together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective sequential Monte Carlo control
    multiplies down: nominal 100 percent times
    assumed degeneracy-and-proposal evidence
    share of 80 percent times assumed
    resampling-and-ancestry documented share of
    70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.
        



Reading: sequential Monte Carlo buys a running posterior from 1000 assumed particles, but the information is rented from the weight spread: one particle at weight 0.5 leaves an effective size of about 3.996, log-weight standard deviation 2 leaves about 18.316, degeneracy compounds over steps and dimensions, a sharp measurement arriving where few particles are cuts the bootstrap filter to about 9.398, and resampling itself keeps only about 632.305 distinct particles and about 231.868 ancestors after 20 rounds. Consequences for the plan: degeneracy and proposal evidence, effective sample size, weight spread against particle count, step and dimension accumulation, innovation, resampling scheme and distinct ancestors, tempering, collapse and log-space arithmetic, inspector sensitivity and effective control, all declared.

Leitura: o Monte Carlo sequencial compra um posterior corrente de 1000 partículas assumidas, mas a informação é alugada do espalhamento dos pesos: uma partícula com peso 0,5 deixa tamanho efetivo de cerca de 3,996, desvio do log-peso de 2 deixa cerca de 18,316, a degenerescência compõe por passos e dimensões, medição nítida chegando onde há poucas partículas corta o filtro bootstrap para cerca de 9,398, e a própria reamostragem mantém só cerca de 632,305 partículas distintas e cerca de 231,868 ancestrais após 20 rodadas. Consequências para o plano: evidência de degenerescência e proposta, tamanho efetivo de amostra, espalhamento de pesos contra contagem de partículas, acúmulo por passo e dimensão, inovação, esquema de reamostragem e ancestrais distintos, tempering, colapso e aritmética em espaço log, sensibilidade do inspetor e controle efetivo, tudo declarado.

## Multilevel Monte Carlo: the coupling is the assumption / Monte Carlo multinível: o acoplamento é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| Fine-coarse correlation 0.99, variances 1 each / Correlação fina-grossa 0,99, variâncias 1 cada | difference variance 0.02 / variância da diferença 0,02 | difference variance near 0 / variância da diferença perto de 0 |
| Coupling rho 0.99 delivered, 0.999 assumed / Acoplamento rho 0,99 entregue, 0,999 assumido | 10 times assumed difference variance / 10 vezes a variância de diferença assumida | assumed variance delivered / variância assumida entregue |
| Beta 2, target 0.01, levels 0 to 5 / Beta 2, meta 0,01, níveis 0 a 5 | cost 720000, about 28.444 times saving / custo 720000, cerca de 28,444 vezes de economia | multilevel always cheaper / multinível sempre mais barato |
| Beta 0, target 0.01 / Beta 0, meta 0,01 | cost 79380000, about 3.876 times plain Monte Carlo / custo 79380000, cerca de 3,876 vezes o Monte Carlo simples | multilevel always cheaper / multinível sempre mais barato |
| Alpha 1, finest level 5, target 0.01 / Alfa 1, nível mais fino 5, meta 0,01 | bias 0.03125, delivered RMSE about 0.03204 / viés 0,03125, RMSE entregue de cerca de 0,03204 | variance budget met, target met / orçamento de variância cumprido, meta cumprida |
| Pilot of 10 samples per level variance / Piloto de 10 amostras por variância de nível | relative sd about 47.14 percent / desvio relativo de cerca de 47,14% | allocation optimal as computed / alocação ótima como calculada |

    Multilevel Monte Carlo: the coupling is the
    assumption.
    
    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. An assumed multilevel
    estimator telescopes over levels 0 to 5 with
    refinement factor 2, but the telescope is
    exact only as algebra: the saving lives in
    the coupling, because with assumed fine and
    coarse variances of 1 each the level
    difference variance 2(1-rho) reads
    2/1/0.2/0.02/0.002 at assumed fine-coarse
    correlation rho 0/0.5/0.9/0.99/0.999, so
    independent fine and coarse runs pay double
    variance for the difference and a coupling
    that delivers rho 0.99 where 0.999 was
    assumed leaves ten times the assumed
    difference variance. Variance decay is the
    second premise: with assumed level variance
    2^(-beta l) and assumed level cost 2^(2l),
    optimal allocation for an assumed root mean
    square error target of 0.01 with half the
    mean square error budget on variance costs
    about 79380000/5711858.582/720000/
    178495.581 cost units at assumed beta
    0/1/2/3, against 20480000 for the finest
    level alone, so beta 2 buys about 28.444
    times saving, beta 1 about 3.586, and beta
    0 loses about 3.876 times against plain
    Monte Carlo -- multilevel is a bet on beta
    against the cost exponent, not a discount.
    At beta 2 every level spends equally:
    assumed optimal samples read
    120000/30000/7500/1875/468.75/117.1875 at
    levels 0 to 5, each level costing 120000 of
    the 720000 total, while at beta 1 the finest
    level alone takes about 33.474 percent of
    spend, so where the money sits diagnoses
    the regime. The target itself is quadratic:
    at beta 2 an assumed target of 0.1/0.01/
    0.001 costs 7200/720000/72000000, a hundred
    times per digit, and the finest level then
    wants only about 1.172 samples at target
    0.1, so integer rounding and a minimum
    sample floor are premises at loose targets.
    Bias is the silent half: with assumed bias
    2^(-alpha L) at finest level 5, bias reads
    about 0.176777/0.03125/0.000977 at assumed
    alpha 0.5/1/2, so at alpha 1 the bias alone
    is over three times the 0.01 target and the
    delivered root mean square error reads about
    0.03204 even with the variance budget met
    exactly; reaching bias at most target over
    sqrt(2) needs finest level 15/8/4 at alpha
    0.5/1/2, and extrapolating the bias from
    the last difference with assumed alpha 1
    when the true alpha is 0.5 understates it
    by a factor of about 2.414. The allocation
    is only as good as its pilot: estimating a
    level variance from an assumed 10/100/1000
    Gaussian pilot samples carries relative
    standard deviation about 47.14/14.213/4.474
    percent, and if every true level variance
    is an assumed 4 times its pilot estimate
    the delivered variance is 4 times budget,
    root mean square error about 0.014142
    before bias, so pilot size and variance
    re-estimation are declared, not assumed.
    Imperfect classification scales the reading
    down together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective multilevel Monte Carlo control
    multiplies down: nominal 100 percent times
    assumed coupling-and-beta evidence share of
    80 percent times assumed bias-and-pilot
    documented share of 70 percent times
    assumed acted-on share of 75 percent reads
    42 percent effective. No value states any
    real lot or supplier.
    
        



Reading: multilevel Monte Carlo telescopes exactly over assumed levels 0 to 5, but the saving is rented from the coupling and the decay rates: correlation 0.99 still leaves difference variance 0.02 and ten times the variance assumed at 0.999, beta 2 costs 720000 against 20480000 for the finest level alone while beta 0 costs 79380000 and loses, and alpha 1 bias at level 5 alone delivers RMSE about 0.03204 against a 0.01 target. Consequences for the plan: coupling evidence, measured beta against cost growth, alpha and finest level, optimal allocation and spend location, target and integer floors, pilot size and variance re-estimation, inspector sensitivity and effective control, all declared.

Leitura: o Monte Carlo multinível telescopa exatamente sobre níveis assumidos 0 a 5, mas a economia é alugada do acoplamento e das taxas de decaimento: correlação 0,99 ainda deixa variância de diferença 0,02 e dez vezes a variância assumida com 0,999, beta 2 custa 720000 contra 20480000 só do nível mais fino enquanto beta 0 custa 79380000 e perde, e o viés com alfa 1 no nível 5 sozinho entrega RMSE de cerca de 0,03204 contra meta de 0,01. Consequências para o plano: evidência de acoplamento, beta medido contra crescimento de custo, alfa e nível mais fino, alocação ótima e localização do gasto, meta e pisos inteiros, tamanho do piloto e reestimação de variância, sensibilidade do inspetor e controle efetivo, tudo declarado.


## Conditional Monte Carlo: the conditional expectation is the assumption / Monte Carlo condicional: a esperança condicional é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| Exact Phi(X), target P(X + Z > 0) / Phi(X) exata, alvo P(X + Z > 0) | variance 1/12, about 0.083333, one third of plain / variância 1/12, cerca de 0,083333, um terço da simples | conditioning always helps / condicionar sempre ajuda |
| Kept variance share q 0.9 / Parcela mantida q 0,9 | standard error factor about 0.948683, saving about 1.111 times / fator de erro-padrão cerca de 0,948683, economia cerca de 1,111 vezes | conditioning always helps a lot / condicionar sempre ajuda muito |
| Exact evaluation costs 3 plain draws / Avaliação exata custa 3 sorteios simples | equal-budget variance factor 1, saving spent / fator de variância em orçamento igual 1, economia gasta | variance factor is the saving / fator de variância é a economia |
| Inner Monte Carlo m 10 / Monte Carlo interno m 10 | equal-budget factor 4 against plain / fator em orçamento igual 4 contra a simples | inner simulation approximates the gain / simulação interna aproxima o ganho |
| Constant bias 0.01, 10000 draws / Viés constante 0,01, 10000 sorteios | RMSE about 0.010408, nominal 95 percent covers about 6.628 percent / RMSE cerca de 0,010408, nominal de 95% cobre cerca de 6,628% | more draws fix it / mais sorteios corrigem |
| Slope k 0.5 at threshold 1 / Inclinação k 0,5 no limiar 1 | bias about 0.08761 / viés cerca de 0,08761 | smooth draws, right answer / sorteios suaves, resposta certa |

    Conditional Monte Carlo: the conditional
    expectation is the assumption.
    
    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. An assumed target is
    p = P(X + Z > 0) = 0.5 with X and Z
    independent standard normal, so the plain
    indicator has assumed variance 0.25, while
    conditioning on X replaces it by the exact
    conditional expectation Phi(X), whose
    variance is 1/12, about 0.083333: exactly
    one third of the plain variance, because
    the law of total variance removes the
    assumed residual share 1/6 that averaging
    over Z analytically integrates away. At an
    assumed 10000 draws the standard error
    reads 0.005 plain against about 0.002887
    conditional, and an assumed standard error
    target of 0.001 wants 250000 plain draws
    against about 83333.333 conditional draws
    -- a real saving, but rented from knowing
    Phi exactly. In general the saving is the
    share q of variance the conditional
    expectation keeps: assumed q of
    0.99/0.9/0.5/0.1/0.01 gives standard
    error factors about
    0.994987/0.948683/0.707107/0.316228/0.1
    and sample savings of about
    1.01/1.111/2/10/100 times, so conditioning
    on a variable that explains little buys
    almost nothing, and conditioning on
    everything is the plain estimator again.
    Cost is the second premise: if one exact
    conditional evaluation costs an assumed
    1/2/3/10 times one plain draw, the
    variance at equal budget reads about
    0.333333/0.666667/1/3.333333 times plain,
    so a conditional form three times as
    expensive as sampling spends the whole
    saving. Approximating the conditional
    expectation by an assumed inner Monte
    Carlo of m draws per outer draw gives
    variance 1/12 + (1/6)/m per outer draw:
    0.25/0.166667/0.116667/0.1/0.085 at
    assumed m 1/2/5/10/100, but at equal total
    draws the variance factor against plain
    reads 1/1.333333/2.333333/4/34, so inner
    simulation never beats plain sampling at
    equal budget -- the gain exists only when
    the conditional expectation is genuinely
    analytic and cheap. A wrong conditional
    form is worse than none: an assumed
    constant bias of 0.001/0.003/0.01/0.03 in
    the conditional expectation leaves root
    mean square error about
    0.003055/0.004163/0.010408/0.030139 at
    the assumed 10000 draws, and the nominal
    95 percent interval covers only about
    93.615/82.006/6.628/0 percent, so more
    draws only sharpen a wrong answer. Slope
    error shows the same trap: at assumed
    threshold 1 the true value is about
    0.23975, and a conditional form Phi(k(X-1))
    with assumed k 0.5/1/2/5 has mean about
    0.32736/0.23975/0.185547/0.1634, bias
    about 0.08761/0/-0.054203/-0.07635, so
    flattening or steepening the conditional
    curve biases the answer even though every
    draw still looks smooth; at threshold 0
    symmetry hides that bias, which is itself
    declared. Imperfect classification scales
    the reading down together: inspector
    sensitivity of an assumed 90/50 percent
    recognises 45/25 of an assumed 50
    defective units in scope. Effective
    conditional Monte Carlo control multiplies
    down: nominal 100 percent times assumed
    conditional-form evidence share of 80
    percent times assumed cost-and-bias
    documented share of 70 percent times
    assumed acted-on share of 75 percent
    reads 42 percent effective. No value
    states any real lot or supplier.
    


Reading: conditional Monte Carlo integrates one assumed variable out exactly and cuts variance to one third in the assumed normal example, but the saving is rented from the exact form: keeping 90 percent of the variance saves only about 1.111 times the samples, an evaluation costing three plain draws spends the whole saving, inner simulation at m 10 is four times worse than plain at equal budget, and a constant bias of 0.01 leaves nominal 95 percent coverage of about 6.628 percent at 10000 draws. Consequences for the plan: conditional-form evidence, kept variance share, evaluation cost, inner-simulation budget, bias and slope error, inspector sensitivity and effective control, all declared.

Leitura: o Monte Carlo condicional integra uma variável assumida exatamente e corta a variância a um terço no exemplo normal assumido, mas a economia é alugada da forma exata: manter 90% da variância economiza só cerca de 1,111 vezes as amostras, uma avaliação custando três sorteios simples gasta toda a economia, simulação interna com m 10 é quatro vezes pior que a simples em orçamento igual, e viés constante de 0,01 deixa cobertura nominal de 95% de cerca de 6,628% com 10000 sorteios. Consequências para o plano: evidência da forma condicional, parcela de variância mantida, custo de avaliação, orçamento de simulação interna, viés e erro de inclinação, sensibilidade do inspetor e controle efetivo, tudo declarado.


## Subset simulation: the intermediate levels are the assumption / Simulação de subconjuntos: os níveis intermediários são a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| p 0.000001, 6 levels q 0.1, 10000 a level / p 0,000001, 6 níveis q 0,1, 10000 por nível | relative SE about 7.348469 percent from 60000 draws / EP relativo cerca de 7,348469% de 60000 sorteios | rare events are now cheap / eventos raros ficaram baratos |
| Plain Monte Carlo, 10000 draws / Monte Carlo simples, 10000 sorteios | zero about 99.004983 percent, relative SE about 999.9995 percent / zero cerca de 99,004983%, EP relativo cerca de 999,9995% | zero hits means p is zero / zero acertos significa p zero |
| Level share q 0.01 / Parcela do nível q 0,01 | 3 levels, relative SE about 17.233688 percent, 100 seeds a level / 3 níveis, EP relativo cerca de 17,233688%, 100 sementes por nível | fewer levels always wins / menos níveis sempre vence |
| Within-level design effect 25 / Efeito de desenho no nível 25 | relative SE about 36.742346 percent / EP relativo cerca de 36,742346% | conditional draws are independent / sorteios condicionais são independentes |
| True conditional share 0.09 treated as 0.1 / Parcela condicional verdadeira 0,09 tratada como 0,1 | product factor about 0.531441, bias about -46.8559 percent / fator de produto cerca de 0,531441, viés cerca de -46,8559% | 10 percent a level is small / 10% por nível é pouco |
| Missed mode, share 0.5 reached / Modo perdido, parcela 0,5 alcançada | bias -50 percent, nominal 95 percent covers about 0.000064 percent / viés -50%, nominal de 95% cobre cerca de 0,000064% | small SE means right region / EP pequeno significa região certa |

    Subset simulation: the intermediate levels
    are the assumption.
    
    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. An assumed rare-event
    probability is p = 0.000001. Plain Monte
    Carlo with an assumed 10000 draws expects
    0.01 hits, reads exactly zero about
    99.004983 percent of the time, and carries
    relative standard error about 999.9995
    percent; an assumed 10 percent relative
    standard error wants 99999900 plain draws.
    Subset simulation splits the event into an
    assumed 6 nested levels each keeping an
    assumed conditional share q = 0.1, so the
    product is exactly the assumed p, and with
    an assumed 10000 independent draws a level
    the relative variance adds to
    6 x 0.9 / 1000 = 0.0054, relative standard
    error about 7.348469 percent from 60000
    total draws -- the plain estimator wants
    185185000 draws for the same relative
    variance, a sample saving of about
    3086.416667 times. That saving is rented
    from the levels. The level share trades
    levels against per-level noise: assumed q
    of 0.5/0.2/0.1/0.05/0.01 needs about
    19.931569/8.584059/6/4.61173/3 levels to
    reach the assumed p and, at the same
    assumed 10000 independent draws a level,
    reads relative standard error about
    4.464479/5.859713/7.348469/9.36071/
    17.233688 percent from about
    199315.686/85840.593/60000/46117.307/30000
    total draws, so smaller q buys fewer draws
    with noisier levels and only 100/1000
    assumed seeds a level at q 0.01/0.1.
    Conditional draws are not independent:
    they are grown from the assumed 1000 seeds
    that pass each level, chains of assumed
    length 10 to refill 10000, and an assumed
    within-level design effect of 1/2/5/10/25
    lifts the relative standard error to about
    7.348469/10.392305/16.431677/23.2379/
    36.742346 percent; correlation between
    level estimates does the same, assumed
    level correlation 0/0.1/0.3/0.5/1 reading
    about 7.348469/9/11.619/13.7477/18
    percent, so the independent-level formula
    is a floor, not the delivered error.
    Fixed thresholds carry product bias: if
    thresholds set from a pilot are treated as
    keeping exactly q = 0.1 while the true
    conditional share at every level is an
    assumed 0.09/0.11/0.08/0.12, the product
    reads about 0.531441/1.771561/0.262144/
    2.985984 times the true p, bias about
    -46.8559/77.1561/-73.7856/198.5984
    percent -- a 10 percent error a level
    compounds over 6 levels, which is why the
    realised fraction at each level is
    estimated, never assumed. A missed mode
    is worse: if the levels only ever reach a
    failure mode carrying an assumed share
    0.99/0.9/0.5/0.1 of the true p, bias reads
    -1/-10/-50/-90 percent while the reported
    relative standard error stays about
    7.348469 percent, and the nominal 95
    percent interval covers only about
    94.788028/72.502227/0.000064/0 percent, so
    a precise subset estimate can be precisely
    about the wrong failure region; nested
    levels that are not monotone in the real
    failure mechanism break the product the
    same way. Rarity is also a premise: at an
    assumed p of 0.5/0.1/0.001 plain Monte
    Carlo with 10000 draws already reads
    relative standard error 1/3/about 31.606961
    percent, so subset machinery earns its
    complexity only where plain sampling reads
    near zero. Imperfect classification scales
    the reading down together: inspector
    sensitivity of an assumed 90/50 percent
    recognises 45/25 of an assumed 50
    defective units in scope. Effective subset
    simulation control multiplies down: nominal
    100 percent times assumed level-and-seed
    evidence share of 80 percent times assumed
    correlation-and-mode documented share of
    70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.
    


Reading: subset simulation splits an assumed p of 0.000001 into 6 assumed levels of conditional share 0.1 and reads relative standard error about 7.348469 percent from 60000 draws where plain Monte Carlo reads zero about 99.004983 percent of the time, but the saving is rented from the levels: design effect 25 lifts the error to about 36.742346 percent, treating a true conditional share of 0.09 as 0.1 biases the product by about -46.8559 percent, and reaching only half the failure probability leaves nominal 95 percent coverage of about 0.000064 percent. Consequences for the plan: level monotonicity and mode reach, conditional share and level count, seeds and chain length, design effect and level correlation, estimated realised fractions, rarity, inspector sensitivity and effective control, all declared.

Leitura: a simulação de subconjuntos divide um p assumido de 0,000001 em 6 níveis assumidos de parcela condicional 0,1 e lê erro-padrão relativo de cerca de 7,348469% a partir de 60000 sorteios onde o Monte Carlo simples lê zero cerca de 99,004983% das vezes, mas a economia é alugada dos níveis: efeito de desenho 25 eleva o erro a cerca de 36,742346%, tratar parcela condicional verdadeira de 0,09 como 0,1 viesa o produto em cerca de -46,8559%, e alcançar só metade da probabilidade de falha deixa cobertura nominal de 95% de cerca de 0,000064%. Consequências para o plano: monotonicidade dos níveis e alcance de modos, parcela condicional e número de níveis, sementes e comprimento de cadeia, efeito de desenho e correlação entre níveis, frações realizadas estimadas, raridade, sensibilidade do inspetor e controle efetivo, tudo declarado.

## Cross-entropy method: the elite sample is the assumption / Método de entropia cruzada: a amostra de elite é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| X > 4, p about 0.0000316712, proposal mu 4 / X > 4, p cerca de 0,0000316712, proposta mu 4 | relative variance about 4.511109 a draw, relative SE about 2.123937 percent at 10000 draws / variância relativa cerca de 4,511109 por sorteio, EP relativo cerca de 2,123937% com 10000 sorteios | adaptation found the event / a adaptação achou o evento |
| Plain Monte Carlo / Monte Carlo simples | relative variance about 31573.385535 a draw, about 3157338.553 draws for 10 percent relative SE / variância relativa cerca de 31573,385535 por sorteio, cerca de 3157338,553 sorteios para EP relativo de 10% | just draw more / é só sortear mais |
| Elite share rho 0.1, no smoothing / Parcela de elite rho 0,1, sem suavização | mu 0, 1.754983, 3.509967, 4.643762 in 3 iterations / mu 0, 1,754983, 3,509967, 4,643762 em 3 iterações | convergence means optimality / convergência significa otimalidade |
| Proposal sigma fitted to elite sd 0.216039 / Sigma da proposta ajustado ao DP da elite 0,216039 | below sigma 0.707107 the second moment is infinite / abaixo de sigma 0,707107 o segundo momento é infinito | tighter proposal, tighter estimate / proposta mais apertada, estimativa mais apertada |
| 100 coordinates from 100 elites / 100 coordenadas de 100 elites | vector RMSE about 0.41126 / EQM vetorial cerca de 0,41126 | elites adapt every coordinate / elites adaptam cada coordenada |
| Two-sided event, right-tail proposal / Evento bilateral, proposta da cauda direita | bias about -50 percent, small reported SE / viés cerca de -50%, EP reportado pequeno | small SE means both modes found / EP pequeno significa modos achados |

    Cross-entropy method: the elite sample
    is the assumption.
    
    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. An assumed score X is
    standard normal and the assumed rare event
    is X > 4, probability p about 0.0000316712.
    Plain Monte Carlo has relative variance
    about 31573.385535 a draw, relative standard
    error about 177.689014 percent at an assumed
    10000 draws, and wants about 3157338.553
    draws for an assumed 10 percent relative
    standard error. The cross-entropy method
    adapts a proposal N(mu, 1) toward the elite
    samples: at an assumed elite share rho = 0.1
    the elite threshold sits 1.281552 above mu
    and the elite mean sits 1.754983 above mu,
    so unsmoothed deterministic updates walk
    mu 0, 1.754983, 3.509967, then past the
    event to 4.643762 in 3 iterations; assumed
    smoothing alpha 0.7/0.5/0.3 takes 4/5/7
    iterations and lands at mu about 4.391285/
    4.076864/3.578774. The adapted proposal is
    where the saving lives: relative variance a
    draw at assumed mu 0/1/2/3/4/5/6 reads
    about 31573.385535/775.816827/52.701129/
    9.338714/4.511109/7.101538/31.750487, so
    mu = 4 reads relative standard error about
    2.123937 percent at 10000 draws and wants
    about 451.111 draws for 10 percent, while
    overshooting to mu = 6 gives most of the
    gain back. The cross-entropy target itself
    is the zero-variance density truncated to
    the event, mean about 4.225607 and standard
    deviation about 0.216039; fitting mu alone
    to 4.225607 reads relative variance about
    4.502442, near the best in this family, but
    fitting the proposal standard deviation to
    the elite spread walks off a cliff: at that
    mu, assumed proposal sigma 1/0.9/0.8/0.75
    reads relative variance about 4.502442/
    3.966846/3.433314/3.167603, improving as
    sigma shrinks toward 0.707107, yet any
    sigma below 0.707107 makes the second
    moment infinite, because the likelihood
    ratio then grows faster than the event tail
    decays -- and the elite standard deviation
    0.216039 is far below that line, so a
    faithfully adapted variance delivers an
    estimator with no finite variance at all,
    however calm a finite sample looks. The
    elite sample is finite: elite variance at
    rho = 0.1 is about 0.169135, so the elite
    mean from an assumed 100/1000/10000 draws a
    iteration (10/100/1000 elites) carries
    standard error about 0.130052/0.041126/
    0.013005 in mu, and adapting an assumed
    1/5/10/50/100 coordinates at once from 100
    elites carries vector root mean square error
    about 0.041126/0.091961/0.130052/0.290805/
    0.41126, so high-dimensional adaptation on
    a small elite mostly fits noise. Elite
    share trades step size against that noise:
    assumed rho 0.5/0.2/0.1/0.05/0.01 steps mu
    by about 0.797885/1.39981/1.754983/
    2.062713/2.665214 a iteration but keeps
    only that share of each batch as elites.
    Adaptation is not free: assumed smoothing
    0.7 at 1000 draws a iteration spends 4000
    adaptation draws before an assumed 10000
    final draws, 40 percent overhead the final
    standard error never mentions, and reusing
    adaptation draws in the final estimate
    biases it toward the elites that chose the
    proposal. A missed mode stays missed: if
    the real event is two-sided, |X| > 4 with
    probability about 0.0000633425, a proposal
    adapted to the right tail alone estimates
    about half of it, bias about -50 percent,
    with a small reported standard error.
    Imperfect classification scales the reading
    down together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective cross-entropy control multiplies
    down: nominal 100 percent times assumed
    elite-and-proposal evidence share of 80
    percent times assumed variance-and-mode
    documented share of 70 percent times
    assumed acted-on share of 75 percent reads
    42 percent effective. No value states any
    real lot or supplier.
    


Reading: the cross-entropy method adapts an assumed proposal toward elite samples and cuts relative variance from about 31573.385535 a draw plain to about 4.511109 at mu 4 for an assumed X > 4 event, but the saving is rented from the elites: fitting proposal sigma to the elite standard deviation 0.216039 crosses the sigma 0.707107 cliff into infinite variance, adapting 100 coordinates from 100 elites carries vector RMSE about 0.41126, adaptation spends 40 percent overhead the final standard error never mentions, and a right-tail proposal misses half a two-sided event. Consequences for the plan: elite share and smoothing, adaptation draws excluded from the final estimate, adapted versus fixed parameters with the sigma cliff checked, elites per coordinate, mode reach, inspector sensitivity and effective control, all declared.

Leitura: o método de entropia cruzada adapta uma proposta assumida rumo às amostras de elite e corta a variância relativa de cerca de 31573,385535 por sorteio no simples para cerca de 4,511109 com mu 4 num evento assumido X > 4, mas a economia é alugada das elites: ajustar o sigma da proposta ao desvio-padrão da elite 0,216039 cruza o precipício de sigma 0,707107 para variância infinita, adaptar 100 coordenadas a partir de 100 elites carrega EQM vetorial cerca de 0,41126, a adaptação gasta 40% de sobrecarga que o erro-padrão final nunca menciona, e proposta da cauda direita perde metade de evento bilateral. Consequências para o plano: parcela de elite e suavização, sorteios de adaptação excluídos da estimativa final, parâmetros adaptados versus fixos com precipício de sigma conferido, elites por coordenada, alcance de modos, sensibilidade do inspetor e controle efetivo, tudo declarado.

## Nested sampling: the live points are the assumption / Amostragem aninhada: os pontos vivos são a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| L(X) = exp(-X / 0.001), H about 5.907755 nats / L(X) = exp(-X / 0,001), H cerca de 5,907755 nats | log Z about -6.907755, sd about 0.243059 at N = 100, about 690.776 iterations to the bulk / log Z cerca de -6,907755, DP cerca de 0,243059 com N = 100, cerca de 690,776 iterações até o grosso | iterations buy precision / iterações compram precisão |
| Mode with prior-mass share 0.001 / Modo com parcela de massa da priori 0,001 | missed by 100 live points about 90.479215 percent of the time, by 1000 about 36.769542 percent / perdido por 100 pontos vivos cerca de 90,479215% das vezes, por 1000 cerca de 36,769542% | live points find every mode / pontos vivos acham cada modo |
| Missed mode carrying 50 percent of evidence / Modo perdido carregando 50% da evidência | log Z bias about -0.693147, nominal 95 percent coverage about 18.625786 percent / viés de log Z cerca de -0,693147, cobertura nominal de 95% cerca de 18,625786% | small reported sd means complete / DP reportado pequeno significa completo |
| Prior widened 10 times / Priori alargada 10 vezes | log Z shifts about -2.302585, H about 8.210340 / log Z desloca cerca de -2,302585, H cerca de 8,210340 | evidence compares only data / evidência compara só dados |
| Replacement design effect 25 / Efeito de desenho da reposição 25 | true log Z sd about 1.215294 against reported 0.243059 at N = 100 / DP verdadeiro de log Z cerca de 1,215294 contra reportado 0,243059 com N = 100 | constrained sampling is exact / amostragem restrita é exata |
| Stopping at X = 0.001 / Parar com X = 0,001 | about 63.212056 percent of evidence uncounted if survivors dropped / cerca de 63,212056% da evidência sem contar se sobreviventes descartados | bulk reached means integral done / grosso alcançado significa integral pronta |

    Nested sampling: the live points
    are the assumption.
    
    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. The assumed likelihood
    as a function of prior mass X in (0, 1] is
    L(X) = exp(-X / 0.001), so the posterior
    occupies an assumed 0.1 percent of the
    prior: evidence Z is 0.001, log Z about
    -6.907755, and information H about
    5.907755 nats. Nested sampling replaces
    the worst of an assumed N live points each
    iteration, shrinking prior mass by a factor
    with mean log shrinkage -1/N and standard
    deviation 1/N a step, so reaching the
    posterior bulk at X = 0.001 takes about
    N times log(1000) iterations: about
    345.388/690.776/2763.102/6907.755 at
    assumed N 50/100/400/1000. The reported
    log-evidence standard deviation sqrt(H/N)
    reads about 0.343737/0.243059/0.121529/
    0.076862 at those N, and an assumed 0.1
    log-evidence standard deviation wants
    about 590.776 live points and about
    4080.933 iterations -- precision is bought
    with live points, not with iterations
    alone, and the shrinkage itself is noisy:
    the standard deviation of log X at the
    bulk is about 0.262826 at N = 100.
    Deterministic expected weights give
    posterior effective sample size exactly
    about 4N, 400/1600/4000 at N 100/400/
    1000, a ceiling real correlated
    replacements only lower. The live points
    must first find every mode: a mode
    occupying an assumed prior-mass share
    0.01/0.001/0.0001 contains none of 100
    assumed initial live points about
    36.603234/90.479215/99.004934 percent of
    the time, and even 1000 live points miss a
    0.001-share mode about 36.769542 percent
    of the time; if the missed mode carries
    an assumed 10/50/90 percent of the true
    evidence, log Z is biased by about
    -0.105361/-0.693147/-2.302585 while the
    reported standard deviation stays about
    0.243059 at N = 100, so nominal 95 percent
    coverage reads about 92.821534/18.625786/
    about 0 percent. The prior is part of the
    answer: widening the assumed prior by
    2/10/100 times with the same likelihood
    peak shifts log Z by about -0.693147/
    -2.302585/-4.605170, lifts H to about
    6.600902/8.210340/10.512925, lifts the
    N = 100 standard deviation to about
    0.256922/0.286537/0.324236 and adds about
    69.315/230.259/460.517 iterations, so
    evidence comparisons across different
    priors compare priors as much as data.
    The likelihood scale is too: tempering
    the assumed likelihood by beta
    0.5/0.9/1.1/2 shifts log Z by about
    0.693147/0.105361/-0.095310/-0.693147.
    Replacement quality is the hidden
    premise: drawing a replacement from the
    prior by rejection accepts with
    probability X, about 10/100/1000/10000
    tries a replacement at assumed X
    0.1/0.01/0.001/0.0001, so constrained
    sampling must do that work some other
    way, and if replacements carry an assumed
    design effect of 2/4/9/25 the true
    log-evidence standard deviation at
    N = 100 reads about 0.343737/0.486117/
    0.729176/1.215294 against the reported
    0.243059. Stopping early truncates the
    integral: stopping at assumed X
    0.001/0.0005/0.0001/0.00001 leaves about
    63.212056/39.346934/9.516258/0.995017
    percent of the evidence uncounted, log Z
    bias about -1/-0.5/-0.1/-0.01 if dropped
    rather than added from the surviving live
    points, and reaching X = 0.00001 already
    takes about 1151.293 iterations at
    N = 100. Imperfect classification scales
    the reading down together: inspector
    sensitivity of an assumed 90/50 percent
    recognises 45/25 of an assumed 50
    defective units in scope. Effective
    nested sampling control multiplies down:
    nominal 100 percent times assumed
    live-point-and-mode evidence share of 80
    percent times assumed prior-and-replacement
    documented share of 70 percent times
    assumed acted-on share of 75 percent
    reads 42 percent effective. No value
    states any real lot or supplier.
    



Reading: nested sampling shrinks assumed prior mass toward an assumed posterior occupying 0.1 percent of the prior and reads log Z about -6.907755 with standard deviation about 0.243059 at 100 live points, but the precision is rented from the live points: a mode with prior-mass share 0.001 is missed about 90.479215 percent of the time at that N, widening the prior 10 times shifts log Z by about -2.302585, replacement design effect 25 makes the true standard deviation about 1.215294, and stopping at the bulk leaves about 63.212056 percent of the evidence uncounted. Consequences for the plan: live points and iterations, H and implied standard deviation, mode reach, prior width and likelihood scale, replacement design effect, stopping rule and survivor add-back, inspector sensitivity and effective control, all declared.

Leitura: a amostragem aninhada encolhe a massa assumida da priori rumo a uma posterior assumida ocupando 0,1% da priori e lê log Z cerca de -6,907755 com desvio-padrão cerca de 0,243059 com 100 pontos vivos, mas a precisão é alugada dos pontos vivos: modo com parcela de massa da priori 0,001 é perdido cerca de 90,479215% das vezes com esse N, alargar a priori 10 vezes desloca log Z em cerca de -2,302585, efeito de desenho da reposição 25 faz o desvio-padrão verdadeiro cerca de 1,215294, e parar no grosso deixa cerca de 63,212056% da evidência sem contar. Consequências para o plano: pontos vivos e iterações, H e desvio-padrão implicado, alcance de modos, largura da priori e escala da verossimilhança, efeito de desenho da reposição, regra de parada e soma dos sobreviventes, sensibilidade do inspetor e controle efetivo, tudo declarado.

## Approximate Bayesian computation: the tolerance is the assumption / Computação bayesiana aproximada: a tolerância é a premissa

Exact arithmetic on assumed premises, not a claim about
any real lot, supplier, site, region or delivery.

Aritmética exata sobre premissas assumidas, sem afirmar
nada sobre lote, fornecedor, sítio, região ou entrega
real.

| Assumed design / Desenho assumido | Reading / Leitura | Naive reading / Leitura ingênua |
|---|---:|---:|
| Prior N(0, 1), summary N(theta, 1), observed 0 / Priori N(0, 1), resumo N(theta, 1), observado 0 | true posterior sd about 0.707107; epsilon 0.5 accepts about 27.632639 percent, sd about 0.721449 / DP verdadeiro da posterior cerca de 0,707107; épsilon 0,5 aceita cerca de 27,632639%, DP cerca de 0,721449 | accepted means posterior / aceito significa posterior |
| Tolerance epsilon 2 / Tolerância épsilon 2 | acceptance about 84.270079 percent, sd about 0.868161, inflated about 22.776553 percent / aceitação cerca de 84,270079%, DP cerca de 0,868161, inflado cerca de 22,776553% | wide tolerance is conservative / tolerância larga é conservadora |
| Tolerance epsilon 0.01, 100000 draws / Tolerância épsilon 0,01, 100000 sorteios | about 564.185 accepts, mean Monte Carlo standard error about 0.02977 / cerca de 564,185 aceitos, erro-padrão de Monte Carlo da média cerca de 0,02977 | narrow tolerance is exact / tolerância estreita é exata |
| 5 independent summaries, epsilon 0.5 / 5 resumos independentes, épsilon 0,5 | joint acceptance about 0.161106 percent, about 620709.199 draws for 1000 accepts / aceitação conjunta cerca de 0,161106%, cerca de 620709,199 sorteios para 1000 aceitos | more summaries, same budget / mais resumos, mesmo orçamento |
| Summary scaled by 10, epsilon kept 0.5 / Resumo multiplicado por 10, épsilon mantido 0,5 | acceptance falls to about 2.82036 percent, about 0.102066 of unscaled / aceitação cai para cerca de 2,82036%, cerca de 0,102066 da sem escala | distance units do not matter / unidades da distância não importam |
| Simulator shift 1 / Deslocamento do simulador 1 | ABC mean about -0.479594 against true mean 0 / média ABC cerca de -0,479594 contra média verdadeira 0 | simulator is not part of the posterior / simulador não é parte da posterior |

    Approximate Bayesian computation: the
    tolerance is the assumption.
    
    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. The assumed prior is
    theta normal with mean 0 and standard
    deviation 1, the assumed summary S given
    theta is normal with mean theta and
    standard deviation 1, and the assumed
    observed summary is 0, so the true
    posterior is normal with mean 0 and
    standard deviation about 0.707107. ABC
    accepts a prior draw when the simulated
    summary lands within an assumed tolerance
    epsilon of the observed one. Acceptance
    reads about 0.564185/5.637198/27.632639/
    52.049988/84.270079/99.9593 percent at
    assumed epsilon 0.01/0.1/0.5/1/2/5, and
    the accepted standard deviation reads
    about 0.707113/0.707695/0.721449/0.760207/
    0.868161/0.998637 against the true
    0.707107: epsilon 2 inflates it about
    22.776553 percent and epsilon 5 about
    41.228612 percent, back toward the prior,
    while nominal 95 percent coverage against
    the true posterior reads about 95.447313/
    96.489848/98.389029/99.436125 percent at
    epsilon 0.5/1/2/5 -- a wide tolerance is
    not conservative about location, only
    vague. The trade is two-sided: with an
    assumed 100000 prior draws, epsilon 0.01
    accepts about 564.185 draws and the mean
    carries Monte Carlo standard error about
    0.02977, epsilon 0.5 accepts about
    27632.639 with standard error about
    0.00434, and epsilon 2 accepts about
    84270.079 with standard error about
    0.002991 around the wrong width. Location
    shrinks too: at epsilon 0.5 and assumed
    observed summary 1/2/3, acceptance reads
    about 21.7415/10.5872/3.1886 percent and
    the ABC mean about 0.479594/0.959671/
    1.440659 against true posterior means
    0.5/1/1.5. Summaries multiply the curse:
    with assumed independent summaries each
    accepting about 27.632639 percent at
    epsilon 0.5, assumed dimension 1/2/5/10/20
    accepts about 27.632639/7.635627/0.161106/
    0.00026/about 0 percent, and 1000 accepted
    draws want about 3618.909/13096.501/
    620709.199/about 385279910/about
    1.484e14 prior draws, so adding summaries
    without shrinking tolerance or changing
    the distance is a budget decision disguised
    as rigour. The distance itself is a
    premise: multiplying the summary by an
    assumed 10 while keeping epsilon 0.5 cuts
    acceptance from about 27.632639 to about
    2.82036 percent, about 0.102066 of the
    unscaled rate, with no change in the
    underlying problem. An insufficient
    summary cannot be repaired by tolerance:
    a second assumed parameter the summary
    never sees keeps its prior standard
    deviation 1 against about 0.707107 if
    observed the same way, twice the variance,
    at every epsilon. The simulator is part
    of the posterior: if simulated summaries
    carry an assumed shift of 0.5/1/2 the ABC
    mean at epsilon 0.5 reads about
    -0.239766/-0.479594/-0.959671 against a
    true mean of 0, and widening the assumed
    prior standard deviation to 0.5/1/2/10
    reads acceptance about 34.5279/27.632639/
    17.6937/3.968 percent and accepted
    standard deviation about 0.450827/
    0.721449/0.923568/1.03526, so prior,
    summary, distance, tolerance and simulator
    are one joint assumption. Imperfect
    classification scales the reading down
    together: inspector sensitivity of an
    assumed 90/50 percent recognises 45/25 of
    an assumed 50 defective units in scope.
    Effective ABC control multiplies down:
    nominal 100 percent times assumed
    summary-and-tolerance evidence share of 80
    percent times assumed distance-and-simulator
    documented share of 70 percent times
    assumed acted-on share of 75 percent
    reads 42 percent effective. No value
    states any real lot or supplier.
    


Reading: ABC accepts simulated summaries within an assumed tolerance of the observed one and reads posterior sd about 0.721449 at epsilon 0.5 against a true 0.707107, but the precision is rented from the tolerance: epsilon 2 inflates sd about 22.776553 percent, epsilon 0.01 accepts only about 564.185 of 100000 draws with mean standard error about 0.02977, 5 summaries want about 620709.199 draws for 1000 accepts, scaling the summary by 10 cuts acceptance to about 0.102066 of unscaled, and a simulator shift of 1 biases the mean to about -0.479594. Consequences for the plan: summary sufficiency and blind parameters, distance scaling, tolerance with acceptance and Monte Carlo error, summary dimension and draw budget, simulator shift, prior width, inspector sensitivity and effective control, all declared.

Leitura: a ABC aceita resumos simulados dentro de uma tolerância assumida do observado e lê DP da posterior cerca de 0,721449 com épsilon 0,5 contra 0,707107 verdadeiros, mas a precisão é alugada da tolerância: épsilon 2 infla o DP cerca de 22,776553%, épsilon 0,01 aceita só cerca de 564,185 de 100000 sorteios com erro-padrão da média cerca de 0,02977, 5 resumos pedem cerca de 620709,199 sorteios para 1000 aceitos, multiplicar o resumo por 10 corta a aceitação para cerca de 0,102066 da sem escala, e deslocamento do simulador de 1 enviesa a média para cerca de -0,479594. Consequências para o plano: suficiência do resumo e parâmetros cegos, escala da distância, tolerância com aceitação e erro de Monte Carlo, dimensão do resumo e orçamento de sorteios, deslocamento do simulador, largura da priori, sensibilidade do inspetor e controle efetivo, tudo declarado.
