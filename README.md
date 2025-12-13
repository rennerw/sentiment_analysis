Projeto# Projeto de Análise de Sentimentos

Este projeto foi realizado como parte de um desafio.  
O foco principal foi no **algoritmo de análise de sentimentos**, sem implementação de outros algoritmos como, por exemplo, **trending topics**.

## 🚀 Passos para rodar

1. Instalar **Git**
2. Clonar o repositório
3. Instalar **Python 3.11+**
4. Instalar dependências: pip install -r requirements.txt
5. python -m pytest --maxfail=1 --disable-warnings -q

# 📌 Todo List

## Trending Logic
- [ ] Implementar agregação e ranqueamento de hashtags conforme regras do desafio  
- [ ] Corrigir sobrescrita de valor durante o loop (atualmente retorna apenas hashtags da última mensagem)  
- [ ] Calcular **pesos temporais** para hashtags  
- [ ] Ajustar ranking com base no **sentimento** associado  
- [ ] Adicionar log específico para **hashtags longas**  
- [ ] Implementar seleção do **Top 5 hashtags**  
- [ ] Tratar **desempates** no ranking  

## Anomaly Detection
- [ ] Implementar detecção de **burst**  
- [ ] Implementar detecção de **alternância exata**  
- [ ] Implementar detecção de **synchronized posting**  
- [ ] Corrigir retorno atual (sempre `false`)  
- [ ] Ajustar `anomaly_type` para o formato esperado  
