"""Adaptação explícita do modelo do professor para uma empresa e 12 meses."""
import math

REGRAS = {
    'receita_base': ('Faturamento-base mensal (R$)', 65000),
    'preco_referencia': ('Preço de referência (R$/mês)', 1000),
    'propaganda_referencia': ('Propaganda de referência (R$/mês)', 6000),
    'consultores_referencia': ('Consultores de referência', 2),
    'horas_consultor': ('Horas produtivas por consultor/mês', 160),
    'horas_cliente': ('Horas por cliente equivalente/mês', 2),
    'limite_extra': ('Limite de extras por consultor/mês', 10),
    'salario_base': ('Salário-base de referência (R$/consultor)', 8500),
    'adicionais_pct': ('Provisão adicional de pessoal (%)', 20),
    'licenca_bi': ('Power BI Pro (R$/usuário/mês)', 80.2),
    'workspace': ('Google Workspace (R$/usuário/mês)', 49),
    'hospedagem': ('Hospedagem web (R$/mês)', 129.99),
    'custo_extra': ('Custo estimado por hora extra (R$)', 42),
    'custo_servico_pct': ('Outros custos variáveis sobre receita (%)', 18),
    'salario_desenvolvedor': ('Salário-base por desenvolvedor (R$/mês)', 7000),
    'fixos': ('Despesas fixas mensais (R$)', 1000),
}

def padrao():
    return {'versao':4, 'regras':{k:v[1] for k,v in REGRAS.items()},
            'decisoes':[dict(preco=700,propaganda=800,consultores=1,clientes_planejados=15,desenvolvedores=2) for _ in range(12)]}

def calcular(cenario):
    if cenario.get('versao') != 4:
        raise ValueError('Cenário de versão anterior. Use o exemplo revisado e preencha as decisões novamente.')
    r=cenario['regras']
    ds=[dict(d,desenvolvedores=d.get('desenvolvedores',r.get('desenvolvedores',1))) for d in cenario['decisoes']]
    if len(ds)!=12: raise ValueError('Informe exatamente 12 meses.')
    for k,(label,_) in REGRAS.items():
        v=r[k]
        if not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or v<0:
            raise ValueError(label+': informe número finito não negativo.')
    for k in ('preco_referencia','propaganda_referencia','consultores_referencia','horas_cliente','horas_consultor'):
        if r[k]<=0: raise ValueError(REGRAS[k][0]+' deve ser maior que zero.')
    if r['custo_servico_pct']>100: raise ValueError('Custo dos serviços deve estar entre 0 e 100%.')
    for mes,d in enumerate(ds,1):
        for key in ('consultores','clientes_planejados','desenvolvedores'):
            x=d[key]
            if not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) or x<0 or int(x)!=x:
                raise ValueError(f'Mês {mes}: {key} deve ser inteiro não negativo.')
    licencas_bi=max(d['consultores'] for d in ds)
    acumulado=0
    rows=[]
    for mes,d in enumerate(ds,1):
        for k in ('preco','propaganda','consultores','clientes_planejados'):
            v=d[k]
            if not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or v<0:
                raise ValueError(f'Mês {mes}: {k} deve ser número finito não negativo.')
        p,a,n=d['preco'],d['propaganda'],d['consultores']
        if p<=0: raise ValueError(f'Mês {mes}: preço deve ser maior que zero.')
        if int(n)!=n: raise ValueError(f'Mês {mes}: consultores devem ser inteiros.')
        # Mesmos três efeitos aditivos de G4, I4 e K4 da aba completa do professor.
        efeito_preco=(r['preco_referencia']-p)/r['preco_referencia']
        efeito_propaganda=(a-r['propaganda_referencia'])/r['propaganda_referencia']
        efeito_consultores=(n-r['consultores_referencia'])/r['consultores_referencia']
        fator=1+efeito_preco+efeito_propaganda+efeito_consultores
        receita_teorica=r['receita_base']*fator
        receita_potencial=max(0,receita_teorica)
        demanda=receita_potencial/p
        horas_normais=n*r['horas_consultor']
        capacidade=horas_normais/r['horas_cliente']
        capacidade_total=(horas_normais+n*r['limite_extra'])/r['horas_cliente']
        planejados=d['clientes_planejados']
        clientes=min(demanda,capacidade_total,planejados)
        extras=max(0,clientes*r['horas_cliente']-horas_normais)
        receita=clientes*p
        salarios=n*r['salario_base']
        adicionais=salarios*r['adicionais_pct']/100
        pessoal=salarios+adicionais
        ferramentas=licencas_bi*r['licenca_bi']+(n+d['desenvolvedores'])*r['workspace']
        salarios_dev=d['desenvolvedores']*r['salario_desenvolvedor']
        provisao_dev=salarios_dev*r['adicionais_pct']/100
        apoio=salarios_dev+provisao_dev
        custo_extra=extras*r['custo_extra']
        servicos=receita*r['custo_servico_pct']/100
        despesas=a+pessoal+custo_extra+servicos+r['fixos']+ferramentas+r['hospedagem']+apoio
        lucro=receita-despesas
        acumulado+=lucro
        row=dict(mes=mes,preco=p,propaganda=a,consultores=n,clientes_planejados=planejados,
            saldo_planejado=planejados-demanda,excesso_planejado=max(0,planejados-capacidade_total),
            efeito_preco=efeito_preco*100,efeito_propaganda=efeito_propaganda*100,
            efeito_consultores=efeito_consultores*100,fator=fator,
            receita_teorica=receita_teorica,receita_potencial=receita_potencial,
            demanda=demanda,capacidade=capacidade,capacidade_total=capacidade_total,
            saldo_capacidade=capacidade-demanda,clientes=clientes,nao_atendidos=demanda-clientes,
            horas_extras=extras,receita=receita,pessoal=pessoal,salarios=salarios,adicionais=adicionais,
            ferramentas=ferramentas,hospedagem=r['hospedagem'],licencas_bi=licencas_bi,
            custo_direto=servicos+ferramentas+r['hospedagem'],apoio_operacional=apoio,desenvolvedores=d['desenvolvedores'],salarios_dev=salarios_dev,provisao_dev=provisao_dev,
            custo_extra=custo_extra,servicos=servicos,fixos=r['fixos'],despesas=despesas,
            lucro=lucro,margem=lucro/receita*100 if receita else None,acumulado=acumulado)
        if any(not math.isfinite(x) for x in row.values() if isinstance(x,(int,float))):
            raise ValueError(f'Mês {mes}: valores excedem os limites numéricos. Revise as entradas.')
        rows.append(row)
    return rows
