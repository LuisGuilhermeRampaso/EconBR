with source as (
    select
        data::date              as data,
        trimestre,
        valor::double           as taxa_desemprego_pct
    from raw.ibge_desemprego
    where valor is not null
)

select * from source
order by data
