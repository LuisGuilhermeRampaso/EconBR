with source as (
    select
        data::date         as data,
        valor::double      as taxa_selic_pct
    from raw.bcb_selic
    where valor is not null
)

select * from source
order by data
