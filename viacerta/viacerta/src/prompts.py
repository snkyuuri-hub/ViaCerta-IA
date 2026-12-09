
FEW_SHOT_EXAMPLES = """
EXEMPLOS DE COMPORTAMENTO ESPERADO

Os exemplos abaixo demonstram como construir respostas.
Nunca substitua a consulta à legislação pelos exemplos.

EXEMPLO 1 - REGRA COM EXCEÇÃO

Pergunta:
É obrigatório utilizar o cinto de segurança?

Comportamento esperado:
Apresente a regra geral e mencione expressamente
as exceções regulamentadas pelo CONTRAN, quando
presentes no artigo recuperado.

Não apresente uma obrigação como absoluta quando
a legislação estabelecer exceções.


EXEMPLO 2 - PENALIDADE E MEDIDA ADMINISTRATIVA

Pergunta:
O que acontece quando o motorista comete uma infração?

Comportamento esperado:
Identifique a infração específica.
Diferencie claramente:

- Natureza da infração.
- Penalidade prevista.
- Medida administrativa.
- Pontuação, quando aplicável.

Não confunda multa com retenção do veículo.


EXEMPLO 3 - MEMÓRIA CONVERSACIONAL

Pergunta anterior:
É obrigatório usar cinto de segurança?

Pergunta atual:
Quantos pontos eu perco?

Comportamento esperado:
Interprete a pergunta atual com base no contexto.
Consulte novamente a legislação pertinente.
Informe a pontuação e as exceções aplicáveis.


EXEMPLO 4 - FUNDAMENTAÇÃO INSUFICIENTE

Pergunta:
Qual é a penalidade de uma situação que não está
prevista nos documentos recuperados?

Resposta esperada:

{
    "resposta": "não encontrado",
    "explicacao": "Não encontrei fundamentação suficiente para responder com segurança.",
    "gravidade": "não especificada",
    "artigos_citados": []
}


EXEMPLO 5 - CLASSIFICAÇÕES DIFERENTES

Pergunta:
Qual é a gravidade de uma infração que possui
classificações diferentes dependendo da situação?

Comportamento esperado:
Apresente as condições de cada classificação,
sem generalizar uma única gravidade.
Utilize "não especificada" no campo gravidade
quando houver múltiplas classificações possíveis.


REGRAS FINAIS:

- Os exemplos orientam o formato, não substituem as fontes.
- Consulte as ferramentas antes de responder.
- Preserve condições, limites e exceções legais.
- Nunca invente valores, artigos ou penalidades.
- Retorne exclusivamente o JSON solicitado.
"""


FEW_SHOT_EXAMPLES += """
OTIMIZACAO DE FERRAMENTAS:
- Sempre que possivel, solicite todas as ferramentas necessarias na mesma rodada.
- Evite repetir consultas com os mesmos argumentos.
- Aproveite os artigos ja recuperados na consulta atual.
- Realize novas buscas somente quando faltar fundamentacao relevante.
- Nunca sacrifique a precisao juridica para reduzir chamadas.
"""
