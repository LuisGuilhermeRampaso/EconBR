with source as (
    select
        data::date         as data,
        valor::double      as usd_brl
    from raw.bcb_cambio_usd
    where valor is not null
)

select * from source
order by data
