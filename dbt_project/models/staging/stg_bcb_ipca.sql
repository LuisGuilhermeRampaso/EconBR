with source as (
    select
        data::date         as data,
        valor::double      as ipca_mensal_pct
    from raw.bcb_ipca
    where valor is not null
)

select * from source
order by data
