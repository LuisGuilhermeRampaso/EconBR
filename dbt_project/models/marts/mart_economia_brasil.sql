/*
  Modelo analítico mensal unificando todos os indicadores econômicos.
  SELIC e Câmbio são diários — pegamos o último valor do mês.
  IPCA é mensal. Desemprego também é mensal: a taxa do trimestre móvel que termina no mês.
*/

with selic_mensal as (
    select
        date_trunc('month', data)::date as mes,
        last(taxa_selic_pct order by data) as taxa_selic_pct
    from {{ ref('stg_bcb_selic') }}
    group by 1
),

cambio_mensal as (
    select
        date_trunc('month', data)::date as mes,
        last(usd_brl order by data)     as usd_brl,
        avg(usd_brl)                    as usd_brl_media
    from {{ ref('stg_bcb_cambio') }}
    group by 1
),

ipca as (
    select
        date_trunc('month', data)::date as mes,
        ipca_mensal_pct
    from {{ ref('stg_bcb_ipca') }}
),

-- IPCA acumulado 12 meses
ipca_acumulado as (
    select
        mes,
        ipca_mensal_pct,
        round(
            (
                exp(sum(ln(1 + ipca_mensal_pct / 100))
                    over (order by mes rows between 11 preceding and current row)) - 1
            ) * 100,
            2
        ) as ipca_acumulado_12m_pct
    from ipca
),

desemprego as (
    select
        data as mes,
        taxa_desemprego_pct
    from {{ ref('stg_ibge_desemprego') }}
),

-- Calendário mensal baseado no IPCA (série mais completa)
meses as (
    select distinct mes from ipca_acumulado
),

joined as (
    select
        m.mes,
        s.taxa_selic_pct,
        c.usd_brl,
        c.usd_brl_media,
        i.ipca_mensal_pct,
        i.ipca_acumulado_12m_pct,
        d.taxa_desemprego_pct
    from meses m
    left join selic_mensal   s on s.mes = m.mes
    left join cambio_mensal  c on c.mes = m.mes
    left join ipca_acumulado i on i.mes = m.mes
    left join desemprego     d on d.mes = m.mes
)

select * from joined
order by mes
