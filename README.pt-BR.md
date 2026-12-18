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

A versão 1.0 desta proposta está completa e publicada: manifesto, plano completo, fontes (textos jurídicos e oficiais primários ao lado de estudos e reportagens secundários, cada um rotulado pelo que é em `docs/SOURCES.md`) e simulações reproduzíveis com uma suíte de 457 testes, contagem que a própria suíte agora verifica contra esta página (veja "Teste as afirmações" abaixo). Os modelos indicam posicionamento urbano útil sob geometria densa de antenas, degradação rápida em geometria rural esparsa e erros regionais de eLoran na casa das dezenas de metros sob ruído controlado — esse número de eLoran é consequência direta da premissa de ruído assumida (o sigma assumido reaparecendo como resultado), não medição nem validação independente de uma rede real.

"100%" aqui significa o pacote em código, documentação e emulação rotulada completo. **Não** significa que o Brasil construiu. Limites honestos pós-v1.0:

- **Sem cotação real de fornecedor** — custos são estimativas de planejamento, não números de licitação.
- **Nenhum serviço construído, adotado ou autorizado** — nenhuma autoridade adotou, financiou ou agendou isto, e um serviço eLoran civil aberto precisaria de destinação de espectro e autorização novas. Este repositório não aguarda resposta de ninguém; é uma proposta, completa nos seus próprios termos.
- **Sem sítios nem propagação medidos** — ruas, prédios, vegetação, terreno e interiores brasileiros não foram medidos; simulação não é medição.
- **Sem pilotos físicos** — nenhuma cidade rodou isto em campo.

**Isto é uma mensagem numa garrafa.** Se você trabalha com telecom, geodésia, aviação, defesa civil ou política pública: pegue, critique, meça, construa a próxima etapa. Abra uma issue; o plano fica mais forte com crítica.

## Limites honestos

- Celulares atuais não recebem eLoran apenas por software; falta antena e receptor para cerca de 100 kHz.
- Antenas de celular funcionam melhor nas cidades e degradam em áreas rurais.
- Sinais de FM/TV podem ajudar como complemento grosseiro ou pesquisa, mas celulares atuais não expõem as medições brutas necessárias para pseudodistâncias precisas.
- Nenhuma camada substitui o GNSS em todo lugar. A resiliência vem de camadas que falham de maneiras diferentes.
- Privacidade é requisito de desenho: cálculo no aparelho como padrão, sem envio contínuo de localização, dados de assistência assinados e incerteza visível.
- Precisão tem condições, e a manchete precisa carregá-las: 30 m no percentil 80 é meta para pilotos urbanos densos e para corredores ou portos eLoran com correções diferenciais e propagação levantada, de dia. eLoran nacional sem correções diferenciais é centenas de metros em planejamento honesto, e o raio de serviço da noite é menor. A seção de métricas do plano separa os casos.
- Os próprios pulsos não são autenticados por arquivos assinados. O repositório agora emula autenticação por divulgação atrasada que limita e expõe uma falsificação local coerente depois de um atraso curto; uma posição calculada antes desse atraso é provisória, e a integridade rápida em tempo real continua um problema aberto, declarado como tal.
- Faixas são brasileiras ou não são nada: LoRa e mesh só nos segmentos de radiação restrita de 902 MHz a 907,5 MHz e de 915 MHz a 928 MHz (a faixa europeia de 868 MHz e uma predefinição estrangeira integral não servem), UWB só sob seus limites locais por aplicação, e o eLoran em 90 kHz a 110 kHz é atribuído à radionavegação mas destinado hoje só ao Serviço Limitado Privado, secundário — um serviço civil aberto precisaria de destinação e autorização novas.
- Transmissores não são o programa. Precificando a geometria de serviço recebível quíntupla (20, 31 ou 54 estações, não uma dúzia nua de cobertura tripla), só o escopo de eLoran, tempo e integração/pilotos vai de £442 milhões a £2.116 milhões em 20 anos sob premissas declaradas, em libras de 2020 — o caso alto cruza £1 bilhão em todos os cenários, £2,07 a £9,91 por habitante — e esse escopo ainda exclui conclusão da aviação, implantação móvel nacional, transição e renovação de equipamentos. Uma sensibilidade, não uma cotação brasileira.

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

Fontes desta seção, com links: a agência finlandesa de transporte e
comunicações sobre interferência em navegação por satélite em 2024, https://www.traficom.fi/en/news/situational-picture-disturbances-satellite-navigation-finland-2024 ;
a declaração conjunta dos aliados do Báltico sobre infraestrutura submarina danificada, https://stm.dk/media/ndolltur/joint-statement-of-the-baltic-sea-nato-allies-summit.pdf ;
e o Banco Nacional da Ucrânia sobre sua rede de agências à prova de apagão, https://p4.bank.gov.ua/en/news/all/mapa-viddilen-mereji-power-banking-teper-u-diyi .

## Teste as afirmações

Você precisa de Python 3.12 ou mais novo (a versão em que esta suíte é rodada) e nada mais — nenhum pacote para instalar, sem rede, sem conta. No Linux ou macOS o comando costuma ser `python3`; no Windows costuma ser `py -3` (o lançador do Python), porque `python3` lá muitas vezes abre uma página de loja em vez de rodar qualquer coisa. De dentro da pasta do repositório:

```bash
python3 simulations/farol_authentication.py   # segundos: falsificação exposta após o atraso
python3 simulations/farol_programme_cost.py   # segundos: escopo eLoran+tempo+pilotos, por habitante
python3 -m unittest discover -s tests         # a suíte completa; minutos, não segundos
python3 simulations/farol_sim.py --help       # o conjunto grande de simulações, explicado antes
python3 -m unittest discover -s tests -p "test_repository_audit.py"  # segundos: links, paridade, afirmações, sem dado pessoal
python3 simulations/farol_sim.py --only holdover_hours  # uma seção de simulação, não todas
```
Sucesso é isto: os dois primeiros comandos imprimem um documento JSON curto cada um e terminam sem erro; a suíte termina com uma linha como `Ran 457 tests` seguida de `OK`. A suíte completa e o `farol_sim.py` sem argumentos levam minutos numa máquina modesta — isso é o esperado, não um travamento; comece pelos dois módulos curtos. Se um comando não for encontrado, falta Python ou, no Windows, você precisa de `py -3` no lugar de `python3` em cada linha acima.

Você não precisa rodar tudo para conferir uma tabela. `python3 simulations/farol_sim.py --list` imprime os nomes das 315 seções, e `--only holdover_hours` roda só aquela seção (repita `--only` para várias); a maioria das seções leva milissegundos, um nome digitado errado vira um erro limpo que sugere o nome mais próximo, e pedidos absurdos de trabalho são recusados de imediato sob tetos declarados de 200.000 trials Monte Carlo e 10.000 iterações de solver, muito acima de qualquer padrão. Rapidez de resposta é tratada como qualidade e, para o receptor, como propriedade de segurança: divulgações-lixo repetidas, divulgações de intervalos já fechados e a divulgação que encerra um jamming não custam mais hashing ilimitado, e magnitudes absurdas são recusadas sem serem formatadas. O resto honesto é que uma chave-lixo distinta longe da última chave confiável ainda custa um hash por intervalo de distância, porque distingui-la da genuína é exatamente esse hashing — um receptor real precisa de rate-limit na camada de rádio, cadeias curtas ou checkpoints assinados, e aqui não se usa orçamento no receptor porque ele deixaria o lixo bloquear a divulgação genuína.

Os modelos da versão 1.0 indicam posicionamento urbano útil com geometria densa e boas medições de distância, degradação rápida com geometria rural esparsa e erros regionais de eLoran na casa das dezenas de metros sob hipóteses controladas de ruído (de novo, a premissa de ruído assumida reaparecendo como resultado, não uma medição). São modelos de planejamento, não medições de campo. Pilotos reais devem medir ruas, prédios, vegetação, relevo, interiores e erros de coordenada brasileiros.

## Chamado

Incluir uma camada terrestre civil no Plano de Ação nacional de PNT. Pilotar o posicionamento por antenas de celular em cidades reais e publicar os resultados. Projetar a rede eLoran. Endurecer o tempo nacional. Construir com debate público, governança interdepartamental e parceria público-privada com pagamento por desempenho medido.

**Não se trata de abandonar o GNSS. Trata-se de não ficar refém dele.**
