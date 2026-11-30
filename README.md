# DataMind AI — Simulador de Gestão de Serviços de Dados

Simulador web que projeta, mês a mês ao longo de 12 meses, a demanda, a capacidade de atendimento e o resultado financeiro de uma empresa de serviços de dados, a partir das decisões do usuário (preço, propaganda, consultores e desenvolvedores).

## Contexto

Projeto da disciplina de **Empreendedorismo** (PUC-SP). O grupo criou o plano de negócios da DataMind AI e eu desenvolvi o simulador que transforma as premissas do plano em cenários comparáveis.

## O que o simulador faz

- Recebe as decisões mensais (ou aplica as mesmas para os 12 meses).
- Calcula a **demanda** a partir do efeito de preço, propaganda e consultores sobre o faturamento-base.
- Calcula a **capacidade de atendimento** (horas normais e extras dos consultores) e quantos clientes ficam sem atendimento.
- Gera o **resultado financeiro**: receita, salários, provisões, custos variáveis, licenças e despesas fixas.
- **Salva e compara cenários** em um banco de dados SQLite local.

Exemplos de cenários exportados estão em `Resultados/` (atendimento ampliado × reduzido).

## Estrutura

```
modelo.py      # regras de negócio e cálculos (Python puro)
servidor.py    # servidor HTTP local + banco SQLite de cenários
index.html     # interface (HTML + JavaScript)
fontes.json    # fontes das premissas
Iniciar.cmd    # atalho para iniciar no Windows
LEIA-ME.txt    # fórmulas e definições detalhadas
Resultados/    # exemplos de saída
```

## Como executar

Requer apenas Python 3 (sem bibliotecas externas).

```bash
python servidor.py
```

No Windows, também é possível dar dois cliques em `Iniciar.cmd`. O navegador abre automaticamente; mantenha a janela do servidor aberta enquanto usa o simulador.

## Limitações

- O modelo de demanda é uma **resposta de premissas**, não uma previsão estatística.
- Os parâmetros (salários, preços de referência, custos) são estimativas do plano de negócios.

## Autoria

- **Maria Gabriela Dumont** — desenvolvimento de toda a parte técnica: modelo de cálculo, servidor, banco de dados e interface.
- Demais integrantes do grupo — plano de negócios, relatório e apresentação.

## Tecnologias

Python (http.server, sqlite3) · HTML · JavaScript

---

**Projeto acadêmico — Bacharelado em Ciência de Dados e Inteligência Artificial | PUC-SP**  
Autora do repositório: [Maria Gabriela Dumont](https://www.linkedin.com/in/maria-gabriela-ferreira-santos-dumont)
