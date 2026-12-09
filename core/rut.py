"""Utilidades para validar y formatear RUT chilenos.

Se usan tanto para el RUT de los pacientes como para el RUT que los
usuarios (administrador / médicos) usan para iniciar sesión.
"""

import re


def limpiar_rut(rut: str) -> str:
    """Deja solo dígitos y el dígito verificador (K incluida), en mayúscula."""
    return re.sub(r"[^0-9kK]", "", rut or "").upper()


def calcular_dv(cuerpo: str) -> str:
    suma = 0
    multiplo = 2
    for digito in reversed(cuerpo):
        suma += int(digito) * multiplo
        multiplo = multiplo + 1 if multiplo < 7 else 2
    resto = suma % 11
    dv = 11 - resto
    if dv == 11:
        return "0"
    if dv == 10:
        return "K"
    return str(dv)


def formatear_rut(rut: str) -> str:
    """Devuelve el RUT en formato XX.XXX.XXX-X. Si no alcanza a tener cuerpo, lo deja tal cual."""
    limpio = limpiar_rut(rut)
    if len(limpio) < 2:
        return limpio
    cuerpo, dv = limpio[:-1], limpio[-1]
    if not cuerpo.isdigit():
        return limpio
    cuerpo_formateado = "{:,}".format(int(cuerpo)).replace(",", ".")
    return f"{cuerpo_formateado}-{dv}"


def rut_valido(rut: str) -> bool:
    limpio = limpiar_rut(rut)
    if len(limpio) < 2:
        return False
    cuerpo, dv = limpio[:-1], limpio[-1]
    if not cuerpo.isdigit():
        return False
    return calcular_dv(cuerpo) == dv
