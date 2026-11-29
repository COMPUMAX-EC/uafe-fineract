"""Configuración desde variables de entorno."""

import os

# Reglas UAFE: el RESU incluye operaciones desde USD 10.000, y las de una misma persona que juntas llegan a ese valor
# en 30 días, en efectivo o no. Verifique los valores vigentes en las resoluciones de la UAFE (uafe.gob.ec)
UMBRAL_UAFE_CENTS = 10_000_00
VENTANA_RESU_DIAS = 30
FRACC_VENTANA_DIAS = 7
FRACC_MIN_OPERACIONES = 3
# Retiro alto: lo define cada cooperativa; este es un valor de ejemplo
UMBRAL_RETIRO_ALTO_CENTS = int(os.environ.get("UMBRAL_RETIRO_ALTO_CENTS", "200000"))  # $2.000

# Conexión a Fineract. Use un usuario de solo lectura: el complemento nunca escribe en Fineract
FINERACT_URL = os.environ.get("FINERACT_URL", "https://localhost:8443/fineract-provider/api/v1")
FINERACT_TENANT = os.environ.get("FINERACT_TENANT", "default")
FINERACT_USUARIO = os.environ.get("FINERACT_USUARIO", "")
FINERACT_CLAVE = os.environ.get("FINERACT_CLAVE", "")
# Solo para el laboratorio con certificado autofirmado. En producción debe quedar en "1"
FINERACT_VERIFICAR_SSL = os.environ.get("FINERACT_VERIFICAR_SSL", "1") != "0"
