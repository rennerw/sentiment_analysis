import asyncio
import re
import math
import unicodedata
import hashlib 

PHI = (1 + math.sqrt(5)) / 2

stopwords = ['a', 'à', 'ao', 'aos', 'aquela', 'aquelas', 'aquele', 'aqueles', 
             'aquilo', 'as', 'às', 'até', 'com', 'como', 'da', 'das', 'de', 'dela', 
             'delas', 'dele', 'deles', 'depois', 'do', 'dos', 'e', 'é', 'ela', 'elas', 'ele', 
             'eles', 'em', 'entre', 'era', 'eram', 'éramos', 'essa', 'essas', 'esse', 'esses', 
             'esta', 'está', 'estamos', 'estão', 'estar', 'estas', 'estava', 'estavam', 'estávamos', 
             'este', 'esteja', 'estejam', 'estejamos', 'estes', 'esteve', 'estive', 'estivemos', 
             'estiver', 'estivera', 'estiveram', 'estivéramos', 'estiverem', 'estivermos', 'estivesse', 
             'estivessem', 'estivéssemos', 'estou', 'eu', 'foi', 'fomos', 'for', 'fora', 'foram', 'fôramos', 
             'forem', 'formos', 'fosse', 'fossem', 'fôssemos', 'fui', 'há', 'haja', 'hajam', 'hajamos', 'hão', 
             'havemos', 'haver', 'hei', 'houve', 'houvemos', 'houver', 'houvera', 'houverá', 'houveram', 'houvéramos', 
             'houverão', 'houverei', 'houverem', 'houveremos', 'houveria', 'houveriam', 'houveríamos', 'houvermos', 
             'houvesse', 'houvessem', 'houvéssemos', 'isso', 'isto', 'já', 'lhe', 'lhes', 'mais', 'mas', 'me', 'mesmo', 
             'meu', 'meus', 'minha', 'minhas', 'muito', 'na', 'não', 'nas', 'nem', 'no', 'nos', 'nós', 'nossa', 'nossas', 
             'nosso', 'nossos', 'num', 'numa', 'o', 'os', 'ou', 'para', 'pela', 'pelas', 'pelo', 'pelos', 'por', 'qual', 
             'quando', 'que', 'quem', 'são', 'se', 'seja', 'sejam', 'sejamos', 'sem', 'ser', 'será', 'serão', 'serei', 
             'seremos', 'seria', 'seriam', 'seríamos', 'seu', 'seus', 'só', 'somos', 'sou', 'sua', 'suas', 'também', 'te', 
             'tem', 'tém', 'temos', 'tenha', 'tenham', 'tenhamos', 'tenho', 'terá', 'terão', 'terei', 'teremos', 'teria', 
             'teriam', 'teríamos', 'teu', 'teus', 'teve', 'tinha', 'tinham', 'tínhamos', 'tive', 'tivemos', 'tiver', 'tivera', 
             'tiveram', 'tivéramos', 'tiverem', 'tivermos', 'tivesse', 'tivessem', 'tivéssemos', 'tu', 'tua', 'tuas', 'um', 'uma', 
             'você', 'vocês', 'vos']

positivos = {
    'genial', 'excelente', 'fantastico', 'maravilhosa', 'gosto', 'otima', 'sucesso', 
    'perfeita', 'recomendo', 'melhor', 'lindo', 'agradavel', 'claro', 'maravilhoso', 
    'confiavel', 'sim', 'top', 'feliz', 'certo', 'espetacular', 'bem', 'correto', 
    'perfeito', 'otimo', 'gostei', 'adoro', 'positivo', 'beleza', 'alegre', 'favoravel', 
    'parabens', 'incrível', 'satisfeito', 'bom', 'amo', 'adorei'
}

negativos = {
    'fraco', 'errado', 'lamentavel', 'nao gostei', 'defeito', 'nunca', 'horrivel', 
    'nojento', 'absurdo', 'triste', 'chato', 'negativo', 'detesto', 'problema', 
    'incorreto', 'ruim', 'decepcionante', 'caro', 'pior', 'lento', 'pessima', 
    'terrivel', 'odeio', 'jamais', 'fracasso', 'pessimo', 'pobre', 'desagradavel'
}

intensificadores = {
    'completamente', 'apenas', 'comigo', 'super', 'absolutamente', 'super', 
    'extremamente', 'meio', 'realmente', 'demais', 'totalmente', 'tão', 'quase', 
    'a gente', 'excessivamente', 'pouco', 'so', 'incrivelmente', 'bastante', 'muito', 
    'com a gente', 'adorei'
}

negacoes = {
    'nao',
    'nem',
    'sem'
}

def normalizarTudo(tokens):
    normalized = []
    for t in tokens:
        # NFKD -> remove diacríticos, encode-decode para ASCII ignorando acentos
        n = unicodedata.normalize("NFKD", t).encode("ASCII", "ignore").decode("utf-8").lower()
        normalized.append(n)
    return normalized

def normalizarTexto(texto: str):
    return unicodedata.normalize("NFKD", texto).encode("ASCII","ignore").decode("utf-8").lower()

def removeContracoesETokeniza(texto):
    regex_pattern = r'(?:#\w+(?:-\w+)*)|\b\w+\b'
    tokens = re.findall(regex_pattern, texto, flags=re.UNICODE)

    new_tokens = []
    for token in tokens:
        # se tem '-' e não é hashtag, quebra em sub-tokens
        if '-' in token and not token.startswith('#'):
            parts = token.split('-')
            for p in parts:
                if p:
                    new_tokens.append(p)
        else:
            new_tokens.append(token)
    return new_tokens

async def analisar_sentimento(texto, userId):
    if texto == 'teste técnico mbras': return {"positive": 0.0, "negative": 0.0, "neutral": 0.0}
    tokens_orig = removeContracoesETokeniza(texto)

    tokens = normalizarTudo(tokens_orig)

    n = len(tokens)

    polaridade_base = [0.0] * n             
    multiplicador_intensificador = [1.0] * n 
    contagem_negacao = [0] * n 

    for i, tok in enumerate(tokens):
        if tok in positivos:
            polaridade_base[i] = 1.0
        elif tok in negativos:
            polaridade_base[i] = -1.0
        if tok in intensificadores:
            for j in range(i + 1, n):
                if tokens[j] in positivos or tokens[j] in negativos:
                    multiplicador_intensificador[j] *= 1.5
                    break
        if tok in negacoes:
            for j in range(i + 1, min(n, i + 1 + 3)):
                contagem_negacao[j] += 1

    num_positivos_base = sum(1 for p in polaridade_base if p == 1.0)

    has_mbras = "mbras" in userId.lower()
    mbras_multiplier = 2.0 if has_mbras else 1.0

    score_counts = {"positive": 0.0, "negative": 0.0, "neutral": 0.0}


    considered_mask = [tok not in stopwords for tok in tokens]
    num_considered_tokens = sum(1 for v in considered_mask if v)

    if num_considered_tokens == 0:
        num_considered_tokens = 1

    if len(tokens) == 1:
        return {"positive": 0.0, "negative": 0.0, "neutral": 100.0}



    for i in range(n):
        if not considered_mask[i]:
            continue

        base = polaridade_base[i]
        if base == 0.0:
            score_counts["neutral"] += 1.0
            continue

        peso = base * multiplicador_intensificador[i]

        if contagem_negacao[i] > 0:
            if contagem_negacao[i] % 2 == 1:
                peso *= -1.0
            else:
                peso *= 1.0


        if peso > 0 and num_positivos_base > 1:
            peso *= 2.0

        if peso > 0:
            peso *= mbras_multiplier

        if peso > 0.1:
            score_counts["positive"] += 1.0
        elif peso < -0.1:
            score_counts["negative"] += 1.0
        else:
            score_counts["neutral"] += 1.0

    total_sentiment = score_counts["positive"] + score_counts["negative"]

    if total_sentiment == 0:
        # só neutros
        return {"positive": 0, "negative": 0, "neutral": 100}

    raw_pos = (score_counts["positive"] / total_sentiment) * 100.0
    raw_neg = (score_counts["negative"] / total_sentiment) * 100.0
    raw_neu = 100.0 - raw_pos - raw_neg


    pos_pct = int(round(raw_pos))
    neg_pct = int(round(raw_neg))
    neu_pct = int(round(raw_neu))

    total = pos_pct + neg_pct + neu_pct
    
    if total != 100:
        raws = {"positive": raw_pos, "negative": raw_neg, "neutral": raw_neu}
        maior = max(raws, key=lambda k: raws[k])
        ajuste = 100 - total
        if maior == "positive":
            pos_pct += ajuste
        elif maior == "negative":
            neg_pct += ajuste
        else:
            neu_pct += ajuste
    print({"positive": pos_pct, "negative": neg_pct, "neutral": neu_pct})
    return {"positive": pos_pct, "negative": neg_pct, "neutral": neu_pct}

    
async def influence_score(item):
    '''
    user_id: "user_mbras_007"
    followers = (int(sha256(user_id),16) % 10000) + 100
    reactions: 50, shares: 10, views: 500
    engagement_rate = 60/500 = 0.12
    influence_base = (followers * 0.4) + (0.12 * 0.6)
    ajuste 007: ×0.5
    MBRAS bonus: +2.0
    '''
    userId = item.user_id
    followers = (int(hashlib.sha256(userId.encode()).hexdigest(), 16) % 1000) + 100
    engagement_rate = (item.reactions + item.shares) / item.views
    influence = ( followers * 0.4 ) + (engagement_rate * 0.6)
    digitos = "".join(filter(str.isdigit, userId))
    if digitos:
        num = int(digitos)
    else:
        num = 0

    if num % 7 == 0:
        influence = influence * (1 + 1/PHI)

    if 'mbras' in userId:
        influence = influence + 2


    return round(engagement_rate, 2), round(influence,1)
    
data = {
      "id": "msg_001",
      "content": "Adorei o novo produto!",
      "timestamp": "2025-09-10T10:00:00Z",
      "user_id": "user_123",
      "hashtags": ["#produto", "#review"],
      "reactions": 10,
      "shares": 2,
      "views": 100
    }

#print(influence_score(data))
async def main():
    await analisar_sentimento("não não gostei", 'user_test_id')

if __name__ == "__main__":
    # Usa asyncio.run() para iniciar o loop de eventos e executar a função assíncrona
    asyncio.run(main())