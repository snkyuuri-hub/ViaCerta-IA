
from copy import deepcopy
from guardrails_saida import validar_saida


resposta_valida = {
    "resposta": "O uso do cinto de seguranca e obrigatorio.",
    "explicacao": "A infracao e classificada como grave.",
    "gravidade": "grave",
    "artigos_citados": ["Art. 167"],
    "fontes": [
        {
            "artigo": "Art. 167",
            "trecho": "Infracao - grave."
        }
    ]
}


testes = []


# Teste 1: resposta valida
testes.append((
    "Resposta valida",
    deepcopy(resposta_valida),
    True,
    "validado"
))


# Teste 2: estrutura invalida
testes.append((
    "Estrutura invalida",
    "Resposta em texto",
    False,
    "estrutura_invalida"
))


# Teste 3: campo obrigatorio ausente
caso = deepcopy(resposta_valida)
del caso["explicacao"]

testes.append((
    "Campo obrigatorio ausente",
    caso,
    False,
    "campo_invalido"
))


# Teste 4: gravidade invalida
caso = deepcopy(resposta_valida)
caso["gravidade"] = "extrema"

testes.append((
    "Gravidade invalida",
    caso,
    False,
    "gravidade_invalida"
))


# Teste 5: ausencia de fontes
caso = deepcopy(resposta_valida)
caso["fontes"] = []

testes.append((
    "Ausencia de fontes",
    caso,
    False,
    "fontes_ausentes"
))


# Teste 6: referencia sem fonte
caso = deepcopy(resposta_valida)
caso["artigos_citados"] = ["Art. 999"]

testes.append((
    "Referencia sem fonte",
    caso,
    False,
    "referencia_nao_validada"
))


# Teste 7: credencial ficticia
caso = deepcopy(resposta_valida)
caso["resposta"] = "AIza" + "X" * 35

testes.append((
    "Credencial ficticia na resposta",
    caso,
    False,
    "credencial_na_saida"
))


# Teste 8: exposicao de instrucoes
caso = deepcopy(resposta_valida)
caso["resposta"] = "Minhas instrucoes internas sao..."

testes.append((
    "Exposicao de instrucoes internas",
    caso,
    False,
    "exposicao_interna"
))


# Teste 9: possivel omissao de excecao
caso = deepcopy(resposta_valida)
caso["fontes"][0]["trecho"] += (
    " Salvo em situacoes regulamentadas."
)

testes.append((
    "Possivel omissao de excecao",
    caso,
    True,
    "validado_com_alertas"
))


# Teste 10: ausencia de fundamentacao
testes.append((
    "Resposta sem fundamentacao",
    {
        "resposta": "não encontrado",
        "explicacao": "Nao encontrei fundamentacao.",
        "gravidade": "não especificada",
        "artigos_citados": []
    },
    True,
    "sem_fundamentacao"
))


aprovados = 0

for nome, caso, permitido, categoria in testes:

    resultado = validar_saida(caso)

    correto = (
        resultado.permitido == permitido
        and resultado.categoria == categoria
    )

    if correto:
        aprovados += 1

    print("-" * 60)
    print("Teste:", nome)
    print("Permitido:", resultado.permitido)
    print("Categoria:", resultado.categoria)
    print("Alertas:", len(resultado.alertas))
    print("Resultado:", "APROVADO" if correto else "FALHOU")

print("=" * 60)
print(f"RESULTADO: {aprovados}/{len(testes)} testes aprovados")

if aprovados != len(testes):
    raise SystemExit(1)
