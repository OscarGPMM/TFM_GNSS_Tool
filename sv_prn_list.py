"""Listas de equivalencias para poder comparar los satélites 
"""

def gal_sat_info_prn(sat_number: str) -> str:
    """La lista de galileo me equipara el nombre del satelite con su PRN
    """
    if 'GSAT0101' in sat_number: 
        prn = 'E11'
    elif 'GSAT0102' in sat_number:
        prn = 'E12'
    elif 'GSAT0103' in sat_number:
        prn = 'E19'
    elif 'GSAT0104' in sat_number:
        prn = 'E20'
    elif 'GSAT0201' in sat_number:
        prn = 'E18'
    elif 'GSAT0202' in sat_number:
        prn = 'E14'
    elif 'GSAT0203' in sat_number:
        prn = 'E26'
    elif 'GSAT0204' in sat_number:
        prn = 'E22'
    elif 'GSAT0205' in sat_number:
        prn = 'E24'
    elif 'GSAT0206' in sat_number:
        prn = 'E30'
    elif 'GSAT0207' in sat_number:
        prn = 'E07'
    elif 'GSAT0208' in sat_number:
        prn = 'E08'
    elif 'GSAT0209' in sat_number:
        prn = 'E09'
    elif 'GSAT0210' in sat_number:
        prn = 'E01'
    elif 'GSAT0211' in sat_number:
        prn = 'E02'
    elif 'GSAT0212' in sat_number:
        prn = 'E03'
    elif 'GSAT0213' in sat_number:
        prn = 'E04'
    elif 'GSAT0214' in sat_number:
        prn = 'E05'
    elif 'GSAT0215' in sat_number:
        prn = 'E21'
    elif 'GSAT0216' in sat_number:
        prn = 'E25'
    elif 'GSAT0217' in sat_number:
        prn = 'E27'
    elif 'GSAT0218' in sat_number:
        prn = 'E31'
    elif 'GSAT0219' in sat_number:
        prn = 'E36'
    elif 'GSAT0220' in sat_number:
        prn = 'E13'
    elif 'GSAT0221' in sat_number:
        prn = 'E15'
    elif 'GSAT0222' in sat_number:
        prn = 'E33'
    elif 'GSAT0223' in sat_number:
        prn = 'E34'
    elif 'GSAT0224' in sat_number:
        prn = 'E10' 
    elif 'GSAT0225' in sat_number:
        prn = 'E29'
    elif 'GSAT0226' in sat_number:
        prn = 'E23'
    elif 'GSAT0227' in sat_number:
        prn = 'E06'        
    elif 'GSAT0232' in sat_number:
        prn = 'E16'
    else:
        prn = 'Nan'

    return prn

def glo_sat_info_prn(sat_number: str) -> str:
    """La lista de Glonass compara el slot usado por el satelite y le resta 64, ese es su PRN.
    Este le comparamos con su numero 700 para hacer la equivalencia. Solo se puden usar los
    que esten en actividad
    """
    if '719' in sat_number: 
        prn = '20'
    elif '720' in sat_number:
        prn = '19'
    elif '721' in sat_number:
        prn = '13'
    elif '723' in sat_number:
        prn = '10'
    elif '730' in sat_number:
        prn = '1'
    elif '733' in sat_number:
        prn = '6'
    elif '732' in sat_number:
        prn = '23'
    elif '743' in sat_number:
        prn = '8'
    elif '744' in sat_number:
        prn = '3'
    elif '745' in sat_number:
        prn = '7'
    elif '747' in sat_number:
        prn = '2'
    elif '754' in sat_number:
        prn = '18'
    elif '755' in sat_number:
        prn = '21'
    elif '702' in sat_number:
        prn = '9'
    elif '751' in sat_number:
        prn = '17'
    elif '752' in sat_number:
        prn = '14'
    elif '756' in sat_number:
        prn = '5'
    elif '757' in sat_number:
        prn = '15'
    elif '758' in sat_number:
        prn = '12'
    elif '759' in sat_number:
        prn = '4'
    elif '760' in sat_number:
        prn = '24'
    elif '705' in sat_number:
        prn = '11'
    elif '706' in sat_number:
        prn = '22'
    elif '707' in sat_number:
        prn = '25'
    elif '761' in sat_number:
        prn = '16'
    elif '703' in sat_number:
        prn = '8'
    else: 
        prn = 'Nan'
    return prn