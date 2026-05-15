from enum import StrEnum


class CurrencyEnum(StrEnum):
    RUB = 'RUB'
    BYN = 'BYN'
    KZT = 'KZT'
    USD = 'USD'
    EUR = 'EUR'
    UZS = 'UZS'


class TimeZoneEnum(StrEnum):
    UTC_0 = 'UTC_0'
    UTC_01 = 'UTC_01'
    UTC_02 = 'UTC_02'
    UTC_03 = 'UTC_03'
    UTC_04 = 'UTC_04'
    UTC_05 = 'UTC_05'
    UTC_06 = 'UTC_06'
    UTC_07 = 'UTC_07'
    UTC_08 = 'UTC_08'
    UTC_09 = 'UTC_09'
    UTC_10 = 'UTC_10'
    UTC_11 = 'UTC_11'
    UTC_12 = 'UTC_12'
    UTC_13 = 'UTC_13'
    UTC_14 = 'UTC_14'


class VATEnum(StrEnum):
    WITHOUT_VAT = 'WITHOUT_VAT'
    VAT_TWENTY_TWO = 'VAT_TWENTY_TWO'
