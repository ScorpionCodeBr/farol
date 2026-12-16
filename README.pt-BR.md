# Farol

**Saber onde estamos, mesmo quando o céu falha.**

*Farol — posicionamento terrestre resiliente para o Brasil (antes TerraPNT Brasil).*

[English](README.md) · [Manifesto](docs/MANIFESTO.pt-BR.md) · [Plano completo](docs/PLAN.pt-BR.md) · [Fontes](docs/SOURCES.md) · [Resultados das simulações](docs/SIMULATION_RESULTS.md)

O Brasil depende de navegação estrangeira por satélite para entregas, cargas rodoviárias, ambulâncias, aviação, portos, agricultura, telecomunicações, energia, finanças e segurança pública. Uma tempestade solar severa, guerra eletrônica, falsificação de sinal ou evento eletromagnético extremo pode degradar essa referência justamente quando o país mais precisa de coordenação.

O Farol é uma proposta aberta de reserva terrestre civil em camadas:

- **Cidades:** posicionamento pelas antenas de telefonia móvel, calculado preferencialmente no celular, com mapas offline previamente baixados, Wi-Fi, Bluetooth e sensores do aparelho.
- **Território amplo e litoral:** rede brasileira eLoran para posição e tempo de longo alcance, primeiro com receptores dedicados e acessórios para celular, avaliando com honestidade a integração futura em aparelhos novos.
- **Aviação e corredores críticos:** conclusão da redundância terrestre de navegação aérea e integração com portos e corredores logísticos.
- **Tempo nacional:** distribuição independente de tempo por fibra, eLoran e relógios locais estáveis, encerrando a dependência circular do tempo de satélite.
- **Camada de emergência:** rádio civil, sinais de oportunidade, nós mesh e balizas locais como complementos — não como substitutos mágicos.

## Estado: v1.0 completa — e o que isso significa, com honestidade

A versão 1.0 desta proposta está completa e publicada: manifesto, plano completo, fontes primárias e simulações reproduzíveis com suíte de 315 testes (veja "Teste as afirmações" abaixo). Os modelos indicam posicionamento urbano útil sob geometria densa de antenas, degradação rápida em geometria rural esparsa e erros regionais de eLoran na casa das dezenas de metros sob ruído controlado — esse número de eLoran é consequência direta da premissa de ruído assumida (o sigma assumido reaparecendo como resultado), não medição nem validação independente de uma rede real.

"100%" aqui significa o pacote em código, documentação e emulação rotulada completo. **Não** significa que o Brasil construiu. Limites honestos pós-v1.0:

- **Sem cotação real de fornecedor** — custos são estimativas de planejamento, não números de licitação.
- **Sem resposta de regulador** — nenhuma autoridade adotou, financiou ou agendou isto.
- **Sem sítios nem propagação medidos** — ruas, prédios, vegetação, terreno e interiores brasileiros não foram medidos; simulação não é medição.
- **Sem pilotos físicos** — nenhuma cidade rodou isto em campo.

**Isto é uma mensagem numa garrafa.** Se você trabalha com telecom, geodésia, aviação, defesa civil ou política pública: pegue, critique, meça, construa a próxima etapa. Abra uma issue; o plano fica mais forte com crítica.

## Limites honestos

- Celulares atuais não recebem eLoran apenas por software; falta antena e receptor para cerca de 100 kHz.
- Antenas de celular funcionam melhor nas cidades e degradam em áreas rurais.
- Sinais de FM/TV podem ajudar como complemento grosseiro ou pesquisa, mas celulares atuais não expõem as medições brutas necessárias para pseudodistâncias precisas.
- Nenhuma camada substitui o GNSS em todo lugar. A resiliência vem de camadas que falham de maneiras diferentes.
- Privacidade é requisito de desenho: cálculo no aparelho como padrão, sem envio contínuo de localização, dados de assistência assinados e incerteza visível.

## Por que agora

O Brasil iniciou um processo nacional de posicionamento, navegação e tempo, e sua autoridade de aviação implanta redundância terrestre para aeronaves equipadas. A localização automática de chamadas de emergência existe. O país possui infraestrutura móvel urbana densa, fibra, padrões atômicos de tempo e redes geodésicas.

O que ainda não possui publicamente é uma camada terrestre civil que permita ao cidadão comum continuar navegando pelo celular quando os sinais de satélite falham, nem uma rede eLoran civil brasileira. Outros países operam ou reconstroem sistemas terrestres de baixa frequência. O Brasil não está atrasado por falta de ativos; está atrasado por falta de integração, decisão pública, financiamento e cronograma.

## Resiliência em guerra híbrida

A questão central é **resiliência em guerra híbrida**. Posição e tempo
por satélite podem ser atacados sem guerra aberta: interferência
deliberada no sinal (jamming), sinal falso que engana o receptor
(spoofing) e sabotagem da infraestrutura em terra fazem a navegação
parar de ser confiável justamente quando o país mais precisa se
coordenar — e a negação pode ser negada pelo autor. No norte da
Europa, interferência repetida em navegação por satélite no Báltico
desde 2023-2024, junto com danos a cabos submarinos de energia e
telecomunicações e casos de sabotagem, levou Finlândia, Suécia e
vizinhos a tratar continuidade de serviços essenciais como preparação
civil, não conveniência técnica. A Ucrânia mostra o outro extremo:
sob invasão, a continuidade de serviços críticos teve de ser
engenheirada sob fogo, porque o modo degradado não existia pronto.

O Farol é a resposta de posição e tempo a esse cenário: uma reserva
terrestre fixa, sob controle nacional, que continua funcionando se o
céu falhar ou for negado. Sem enlace único para cortar, sem
constelação estrangeira para depender, e com incerteza declarada em
vez de posição falsa com aparência de precisão. Como no Pix Mesh, o
modo degradado precisa ser planejado em tempo de paz, porque em crise
não há tempo de inventá-lo.

Fontes desta seção: relatórios finlandeses e bálticos sobre ameaças
híbridas, cabos submarinos e interferência em navegação por satélite,
2023-2026; relatórios do Banco Nacional da Ucrânia sobre continuidade
em guerra, 2022-2025 (as mesmas fontes já citadas no Pix Mesh).

## Teste as afirmações

O repositório inclui simulações reproduzíveis e testes automatizados:

```bash
python3 simulations/farol_sim.py
python3 -m unittest discover -s tests -v
```

Os modelos da versão 1.0 indicam posicionamento urbano útil com geometria densa e boas medições de distância, degradação rápida com geometria rural esparsa e erros regionais de eLoran na casa das dezenas de metros sob hipóteses controladas de ruído (de novo, a premissa de ruído assumida reaparecendo como resultado, não uma medição). São modelos de planejamento, não medições de campo. Pilotos reais devem medir ruas, prédios, vegetação, relevo, interiores e erros de coordenada brasileiros.

## Chamado

Incluir uma camada terrestre civil no Plano de Ação nacional de PNT. Pilotar o posicionamento por antenas de celular em cidades reais e publicar os resultados. Projetar a rede eLoran. Endurecer o tempo nacional. Construir com debate público, governança interdepartamental e parceria público-privada com pagamento por desempenho medido.

**Não se trata de abandonar o GNSS. Trata-se de não ficar refém dele.**
